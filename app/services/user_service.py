from typing import Optional, Union
from sqlalchemy import select
from sqlalchemy.orm import Session
try:
    from sqlalchemy.ext.asyncio import AsyncSession
except Exception:  # very old SQLAlchemy
    class AsyncSession: ...  # type: ignore

from app.core.security import get_password_hash
from app.models.user import User  # adjust if your model path differs

SessionType = Union[Session, AsyncSession]

async def get_by_email(db: SessionType, email: str) -> Optional[User]:
    # AsyncSession path
    if isinstance(db, AsyncSession):
        result = await db.execute(select(User).where(User.email == email))
        return result.scalars().first()
    # Sync Session path
    return db.query(User).filter(User.email == email).first()

async def create_user(
    db: SessionType,
    email: str,
    password: str,
    full_name: Optional[str] = None,
) -> User:
    user = User(email=email)
    if hasattr(User, "full_name") and full_name is not None:
        setattr(user, "full_name", full_name)

    # pick correct password column
    pw_attr = "password" if hasattr(User, "password") else ("hashed_password" if hasattr(User, "hashed_password") else None)
    if pw_attr is None:
        raise RuntimeError("User model has no password/hashed_password field")

    hashed = get_password_hash(password)
    setattr(user, pw_attr, hashed)

    if isinstance(db, AsyncSession):
        db.add(user)
        await db.commit()
        await db.refresh(user)
    else:
        db.add(user)
        db.commit()
        db.refresh(user)
    return user
