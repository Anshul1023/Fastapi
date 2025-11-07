from pydantic import BaseModel, EmailStr, Field
from typing import Literal
from pydantic import ConfigDict

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    first_name: str | None = None
    last_name: str | None = None

class UserRead(BaseModel):
    id: int
    email: EmailStr
    role: str
    first_name: str | None = None
    last_name: str | None = None
    model_config = ConfigDict(from_attributes=True) 

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
from typing import Literal
class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: Literal["bearer"] = "bearer"

