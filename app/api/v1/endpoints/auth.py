from fastapi import APIRouter, Depends, HTTPException, status, Body
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.session import get_session
from app.models.user import User
from app.core.security import verify_password, create_access_token  # existing dev-2 helpers

class LoginRequest(BaseModel):
    # use email here; if you prefer "username", keep EmailStr so it’s validated
    username: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

async def _get_user_by_email(db: AsyncSession, email: str):
    res = await db.execute(select(User).where(User.email == email))
    return res.scalar_one_or_none()

@router.post("/login", response_model=Token, summary="Login with JSON body")
async def login(payload: LoginRequest = Body(...), db: AsyncSession = Depends(get_session)):
    user = await _get_user_by_email(db, payload.username)
    if not user or not verify_password(payload.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token(subject=user.email)
    return Token(access_token=token)
