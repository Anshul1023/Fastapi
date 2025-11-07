from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
from jose import jwt

# session getter (works for dev-1 or dev-2 layouts)
try:
    from app.db.session import get_session as _get_session

    get_session = _get_session
except Exception:
    try:
        from app.db.session import get_db as _get_session

        get_session = _get_session
    except Exception:
        from app.db.session import async_session

        async def get_session():
            async with async_session() as s:
                yield s

# settings (SECRET_KEY / ALGORITHM)
try:
    from app.core.settings import settings
except Exception:
    from app.core.config import settings

from app.models.user import User
from app.schemas.user import UserCreate, UserPatch, UserResponse
from app.core.security import get_password_hash

# IMPORTANT: no prefix here (main.py already uses prefix="/api/v1")
router = APIRouter(tags=["users"])
bearer = HTTPBearer()


def _verify(token: str) -> None:
    try:
        jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        )


async def _next_user_id(db: AsyncSession) -> str:
    # pick next number from numeric ids or 'userN'
    res = await db.execute(
        text(
            r"""
            WITH nums AS (
                SELECT CASE
                    WHEN id ~ '^[0-9]+$' THEN id::int
                    WHEN id ~ '^user([0-9]+)$' THEN regexp_replace(id,'^user([0-9]+)$','\1')::int
                    ELSE NULL
                END AS n
                FROM users
            )
            SELECT COALESCE(MAX(n),0)
            """
        )
    )
    n = res.scalar_one()
    return f"user{n+1}"


def _to_resp(u: User) -> UserResponse:
    return UserResponse(
        id=getattr(u, "id", None),
        email=getattr(u, "email", None),
        first_name=getattr(u, "first_name", None),
        last_name=getattr(u, "last_name", None),
        is_active=getattr(u, "is_active", True),
        created_at=getattr(u, "created_at", None),
        updated_at=getattr(u, "updated_at", None),
    )

@router.post("/users", response_model=UserResponse, summary="Create user (dev-1 body; public)")
async def create_user(
    payload: UserCreate,
    db: AsyncSession = Depends(get_session),
):
    # _verify(creds.credentials)  # removed (public)

    # unique email
    if (await db.execute(select(User).where(User.email == payload.email))).scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Email already exists")

    uid = await _next_user_id(db)
    u = User(
        id=uid,
        email=payload.email,
        first_name=payload.first_name,
        last_name=payload.last_name,
        is_active=True,  # keep if your model has it; otherwise delete this line only
        password=get_password_hash(payload.password),
    )
    db.add(u)
    await db.commit()
    await db.refresh(u)
    return _to_resp(u)



@router.get("/users", response_model=List[UserResponse], summary="Users List (auth)")
async def list_users(
    db: AsyncSession = Depends(get_session),
    creds: HTTPAuthorizationCredentials = Depends(bearer),
):
    _verify(creds.credentials)
    rows = (await db.execute(select(User).order_by(User.id))).scalars().all()
    return [_to_resp(u) for u in rows]


@router.get("/user/email/{email}", response_model=UserResponse, summary="User by Email (auth)")
async def get_user_by_email(
    email: str,
    db: AsyncSession = Depends(get_session),
    creds: HTTPAuthorizationCredentials = Depends(bearer),
):
    _verify(creds.credentials)
    u = (await db.execute(select(User).where(User.email == email))).scalar_one_or_none()
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    return _to_resp(u)


@router.patch("/user/email/{email}", response_model=UserResponse, summary="Patch User by Email (auth)")
async def patch_user_by_email(
    email: str,
    payload: UserPatch,
    db: AsyncSession = Depends(get_session),
    creds: HTTPAuthorizationCredentials = Depends(bearer),
):
    _verify(creds.credentials)
    u = (await db.execute(select(User).where(User.email == email))).scalar_one_or_none()
    if not u:
        raise HTTPException(status_code=404, detail="User not found")

    if payload.first_name is not None:
        u.first_name = payload.first_name
    if payload.last_name is not None:
        u.last_name = payload.last_name
    if payload.password is not None:
        u.password = get_password_hash(payload.password)

    await db.commit()
    await db.refresh(u)
    return _to_resp(u)


@router.put("/user/email/{email}", response_model=UserResponse, summary="Put User by Email (auth)")
async def put_user_by_email(
    email: str,
    payload: UserPatch,
    db: AsyncSession = Depends(get_session),
    creds: HTTPAuthorizationCredentials = Depends(bearer),
):
    _verify(creds.credentials)
    u = (await db.execute(select(User).where(User.email == email))).scalar_one_or_none()
    if not u:
        raise HTTPException(status_code=404, detail="User not found")

    # treat as full update of allowed fields
    if payload.first_name is not None:
        u.first_name = payload.first_name
    if payload.last_name is not None:
        u.last_name = payload.last_name
    if payload.password is not None:
        u.password = get_password_hash(payload.password)

    await db.commit()
    await db.refresh(u)
    return _to_resp(u)


@router.delete("/user/email/{email}", status_code=204, summary="Delete User by Email (auth)")
async def delete_user_by_email(
    email: str,
    db: AsyncSession = Depends(get_session),
    creds: HTTPAuthorizationCredentials = Depends(bearer),
):
    _verify(creds.credentials)
    u = (await db.execute(select(User).where(User.email == email))).scalar_one_or_none()
    if not u:
        raise HTTPException(status_code=404, detail="User not found")

    await db.delete(u)
    await db.commit()
    return
