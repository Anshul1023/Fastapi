from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List

class PostCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1)

class PostUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    content: Optional[str] = Field(default=None, min_length=1)

class PostRead(BaseModel):
    id: int
    title: str
    content: str
    owner_id: int
    model_config = ConfigDict(from_attributes=True)

class DeleteResult(BaseModel):
    id: int
    message: str
