from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.user import User
from app.core.security import get_password_hash

def get_by_email(db: Session, email: str) -> User | None:
    stmt = select(User).where(User.email == email)
    return db.execute(stmt).scalars().first()

def create_user(db: Session, email: str, password: str, role: str = "USER",
                first_name: str | None = None, last_name: str | None = None) -> User:
    user = User(
        email=email,
        password_hash=get_password_hash(password),
        role=role,
        first_name=first_name,
        last_name=last_name,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user






