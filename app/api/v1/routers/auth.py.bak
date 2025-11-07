
# from fastapi import APIRouter, Depends, HTTPException, status
# from sqlalchemy.orm import Session
# # ⬇ replace OAuth2 imports with HTTPBearer
# from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

# from app.db.session import get_db
# from app.core.security import verify_password, create_access_token, create_refresh_token, decode_access_token, decode_refresh_token
# from app.services.user_service import get_by_email, create_user
# from app.schemas.user import UserCreate, UserRead, LoginRequest, Token

# router = APIRouter(prefix="/auth", tags=["auth"])

# # ⬇ NEW: simple bearer scheme for Swagger "Authorize"
# bearer_scheme = HTTPBearer(auto_error=True)

# @router.post("/signup", response_model=UserRead, status_code=status.HTTP_201_CREATED)
# def signup(payload: UserCreate, db: Session = Depends(get_db)):
#     existing = get_by_email(db, payload.email)
#     if existing:
#         raise HTTPException(status_code=400, detail="Email already registered")
#     user = create_user(
#         db,
#         email=payload.email,
#         password=payload.password,
#         first_name=payload.first_name,
#         last_name=payload.last_name,
#     )
#     return user

# #  keep JSON body login (no form change needed)
# @router.post("/login", response_model=Token)
# def login(payload: LoginRequest, db: Session = Depends(get_db)):
#     user = get_by_email(db, payload.email)
#     if not user or not verify_password(payload.password, user.password_hash):
#         raise HTTPException(status_code=401, detail="Invalid credentials")
#     token = create_access_token(subject=user.email)
#     return {"access_token": token, "token_type": "bearer"}

# # ⬇ UPDATED: read bearer token from Authorization header
# def get_current_user(
#     creds: HTTPAuthorizationCredentials = Depends(bearer_scheme),
#     db: Session = Depends(get_db),
# ):
#     token = creds.credentials  # "Bearer <token>" me se token part
#     try:
#         data = decode_access_token(token)
#         email = data.get("sub")
#         if not email:
#             raise HTTPException(status_code=401, detail="Invalid token (no sub)")
#         user = get_by_email(db, email)
#         if not user:
#             raise HTTPException(status_code=401, detail="User not found")
#         return user
#     except Exception:
#         raise HTTPException(status_code=401, detail="Invalid or expired token")

# @router.get("/me", response_model=UserRead)
# def me(current_user = Depends(get_current_user)):
#     return current_user

from typing import Optional
from pydantic import BaseModel, EmailStr
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.security import verify_password, create_access_token, create_refresh_token, decode_access_token, decode_refresh_token
from app.services.user_service import get_by_email, create_user
from app.schemas.user import UserCreate, UserRead, LoginRequest, Token, TokenPair


router = APIRouter(prefix="/auth", tags=["auth"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


@router.post("/signup", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def signup(payload: UserCreate, db: Session = Depends(get_db)):
    if not payload.first_name or payload.first_name.strip() == "":
        raise HTTPException(status_code=422, detail="First name is required")
    if get_by_email(db, payload.email):
        raise HTTPException(status_code=400, detail="Email already registered")
    user = create_user(
        db,
        email=payload.email,
        password=payload.password,
        first_name=payload.first_name,
        last_name=payload.last_name,
    )
    return UserRead.model_validate(user)


@router.post("/login", response_model=TokenPair)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = get_by_email(db, payload.email)
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="username or password incorrect")
    access = create_access_token(subject=user.email)
    refresh = create_refresh_token(subject=user.email)
    return TokenPair(access_token=access, refresh_token=refresh)

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        data = decode_access_token(token)
        email = data.get("sub")
        if not email:
            raise HTTPException(status_code=401, detail="Invalid token")
        user = get_by_email(db, email)
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

@router.get("/me", response_model=UserRead)
def me(user = Depends(get_current_user)):
    return UserRead.model_validate(user)

@router.post("/refresh", response_model=Token)
def refresh(token: str = Depends(oauth2_scheme)):
    try:
        data = decode_refresh_token(token)
        email = data.get("sub")
        if not email:
            raise HTTPException(status_code=401, detail="Invalid token")
        new_access = create_access_token(subject=email)
        return Token(access_token=new_access)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
