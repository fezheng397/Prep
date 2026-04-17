"""Pydantic schemas for API request/response."""

from datetime import datetime
from pydantic import BaseModel, ConfigDict


class ItemCreate(BaseModel):
    """Schema for creating an item."""

    name: str


class ItemResponse(BaseModel):
    """Schema for item response."""

    id: int
    name: str

class UserResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: str

    model_config = ConfigDict(from_attributes=True)

class PostResponse(BaseModel):
    id: int
    author_id: int
    content: str
    created_at: datetime
    author: UserResponse

    model_config = ConfigDict(from_attributes=True)

class PostsResponse(BaseModel):
    has_more: bool
    next_cursor: str
    posts: list[PostResponse]