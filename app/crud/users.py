from typing import Optional, List
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.core.security import get_password_hash

async def _next_user_id(db: AsyncSession) -> str:
    sql = text("""
        SELECT COALESCE(
          MAX(
            CASE
              WHEN id ~ '^[0-9]+$' THEN id::int
              WHEN id ~ '^user([0-9]+)$' THEN (regexp_match(id, '^user([0-9]+)$'))[1]::int
              ELSE 0
            END
          ), 0
        ) AS max_n
        FROM users;
    """)
    res = await db.execute(sql)
    n = (res.scalar() or 0) + 1
    return f"user{n}"

async def list_users(db: AsyncSession) -> List[User]:
    res = await db.execute(select(User))
    return res.scalars().all()

async def get_user_by_email(db: AsyncSession, email: str) -> Optional[User]:
    res = await db.execute(select(User).where(User.email == email))
    return res.scalars().first()

async def create_user(db: AsyncSession, u) -> User:
    uid = await _next_user_id(db)
    obj = User(
        id=uid,
        email=u.email,
        first_name=getattr(u, "first_name", None),
        last_name=getattr(u, "last_name", None),
        is_active=getattr(u, "is_active", True),
        password=get_password_hash(u.password),
    )
    db.add(obj)
    await db.commit()
    await db.refresh(obj)
    return obj

async def update_user_by_email(db: AsyncSession, email: str, u) -> Optional[User]:
    obj = await get_user_by_email(db, email)
    if not obj:
        return None
    if getattr(u, "first_name", None) is not None:
        obj.first_name = u.first_name
    if getattr(u, "last_name", None) is not None:
        obj.last_name = u.last_name
    if getattr(u, "full_name", None):
        parts = (u.full_name or "").split()
        if parts:
            obj.first_name = parts[0]
            obj.last_name = " ".join(parts[1:]) if len(parts) > 1 else None
    if getattr(u, "is_active", None) is not None:
        obj.is_active = u.is_active
    if getattr(u, "password", None):
        obj.password = get_password_hash(u.password)
    await db.commit()
    await db.refresh(obj)
    return obj

async def delete_user_by_email(db: AsyncSession, email: str) -> bool:
    obj = await get_user_by_email(db, email)
    if not obj:
        return False
    await db.delete(obj)
    await db.commit()
    return True
