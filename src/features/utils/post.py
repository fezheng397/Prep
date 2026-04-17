import base64
import json

from datetime import datetime
from features.models import Post
from pydantic import BaseModel

class PostCursor(BaseModel):
  created_at: datetime
  id: int

def encode_cursor(post: Post) -> str:
    data = PostCursor(created_at=post.created_at, id=post.id).model_dump(mode="json")
    return base64.b64encode(json.dumps(data).encode()).decode()

def decode_cursor(cursor: str) -> PostCursor:
    data = json.loads(base64.b64decode(cursor).decode())
    return PostCursor.model_validate(data)