import redis
from app.core.config import get_settings
from typing import List
import json
from fastapi import APIRouter, Depends, HTTPException, status, Query, Request, Response
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.post import PostCreate, PostUpdate, PostRead, DeleteResult
from app.services.post_service import create_post, get_post, list_posts, update_post, delete_post, count_posts
from app.api.v1.auth import get_current_user
from app.core.infra import limiter, redis_client
from app.core.rbac import ensure_owner_or_admin
from app.observability.metrics import record_cache_hit, record_cache_miss

settings = get_settings()
router = APIRouter(prefix="/posts", tags=["posts"])

def _list_key(limit:int, offset:int, q:str|None=None, owner_id:int|None=None)->str:
    return f"posts:list:{limit}:{offset}:{q or ''}:{owner_id or ''}"

def _detail_key(pid:int)->str:
    return f"posts:detail:{pid}"

def _invalidate_lists():
    try:
        for k in redis_client.scan_iter("posts:list:*"):
            redis_client.delete(k)
    except redis.ConnectionError:
        pass

@router.post("", response_model=PostRead, status_code=status.HTTP_201_CREATED)
@limiter.limit("20/minute")
def create_post_ep(payload: PostCreate, request: Request, db: Session = Depends(get_db), user=Depends(get_current_user)):
    post = create_post(db, title=payload.title, content=payload.content, owner_id=user.id)
    _invalidate_lists(); redis_client.delete(_detail_key(post.id))
    return post

@router.get("", response_model=List[PostRead])
@limiter.limit("60/minute")
def list_posts_ep(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    q: str | None = None,
    owner_id: int | None = Query(default=None, ge=1),
):
    key = _list_key(limit, offset, q, owner_id)
    cached = redis_client.get(key)
    if cached:
        record_cache_hit('posts')
        return [PostRead.model_validate(p) for p in json.loads(cached)]
    else:
        record_cache_miss('posts')
    items = list_posts(db, limit=limit, offset=offset, q=q, owner_id=owner_id)
    payload = [PostRead.model_validate(i).model_dump() for i in items]
    redis_client.setex(key, settings.CACHE_TTL_SECONDS, json.dumps(payload))
    return items

@router.get("/{post_id}", response_model=PostRead)
@limiter.limit("60/minute")
def get_post_ep(post_id: int, request: Request, db: Session = Depends(get_db)):
    key = _detail_key(post_id)
    cached = redis_client.get(key)
    if cached:
        record_cache_hit('posts')
        return PostRead.model_validate_json(cached)
    else:
        record_cache_miss('posts')
    post = get_post(db, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    data = PostRead.model_validate(post).model_dump_json()
    redis_client.setex(key, settings.CACHE_TTL_SECONDS, data)
    return post

@router.put("/{post_id}", response_model=PostRead)
@limiter.limit("20/minute")
def update_post_ep(post_id: int, payload: PostUpdate, request: Request, db: Session = Depends(get_db), user=Depends(get_current_user)):
    post = get_post(db, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    ensure_owner_or_admin(post.owner_id, user)
    updated = update_post(db, post, title=payload.title, content=payload.content)
    _invalidate_lists(); redis_client.delete(_detail_key(post_id))
    return updated

@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
@limiter.limit("20/minute")
def delete_post_ep(post_id: int, request: Request, db: Session = Depends(get_db), user=Depends(get_current_user)):
    post = get_post(db, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    ensure_owner_or_admin(post.owner_id, user)
    delete_post(db, post)
    _invalidate_lists(); redis_client.delete(_detail_key(post_id))
    return Response(status_code=status.HTTP_204_NO_CONTENT)

# Optional admin mini-report (RBAC sample)
from fastapi import Depends
from sqlalchemy import func, select
from app.core.rbac import require_roles
from app.models.post import Post
@router.get("/admin/report", dependencies=[Depends(require_roles("ADMIN"))])
def posts_admin_report(db: Session = Depends(get_db)):
    total = db.scalar(select(func.count()).select_from(Post)) or 0
    return {"total_posts": total}
