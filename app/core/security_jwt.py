from datetime import datetime, timedelta, timezone
import hashlib
from typing import Dict
from jose import jwt
from passlib.context import CryptContext
from app.core.settings import settings

pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain: str, hashed: str) -> bool:
    try:
        if hashed.startswith("$2"):
            return pwd_ctx.verify(plain, hashed)
    except Exception:
        pass
    return hashlib.sha256(plain.encode()).hexdigest() == hashed

def create_access_token(sub: str, minutes: int = settings.ACCESS_TOKEN_EXPIRE_MINUTES) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=minutes)
    payload: Dict[str, object] = {"sub": sub, "exp": expire, "type": "access"}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
