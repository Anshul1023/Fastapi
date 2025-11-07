from sqlalchemy.orm import Session
from sqlalchemy import select,func
from typing import Sequence, Optional
from app.models.post import Post
from sqlalchemy import or_

def create_post(db: Session, *, title: str, content: str, owner_id: int) -> Post:
    post = Post(title=title, content=content, owner_id=owner_id)
    db.add(post); db.commit(); db.refresh(post)
    return post

def get_post(db: Session, post_id: int) -> Optional[Post]:
    return db.execute(select(Post).where(Post.id == post_id)).scalars().first()


def list_posts(db: Session, *, limit: int = 10, offset: int = 0,
               q: str | None = None, owner_id: int | None = None):
    stmt = select(Post)
    if q:
        like = f"%{q}%"
        stmt = stmt.where(or_(Post.title.ilike(like), Post.content.ilike(like)))
    if owner_id:
        stmt = stmt.where(Post.owner_id == owner_id)
    stmt = stmt.order_by(Post.id.desc()).limit(limit).offset(offset)
    return db.execute(stmt).scalars().all()


def update_post(db: Session, post: Post, *, title: Optional[str], content: Optional[str]) -> Post:
    if title is not None: post.title = title
    if content is not None: post.content = content
    db.commit(); db.refresh(post); return post

def delete_post(db: Session, post: Post) -> None:
    db.delete(post); db.commit()

def count_posts(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(Post)) or 0