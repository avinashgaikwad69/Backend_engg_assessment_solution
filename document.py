from pydantic import BaseModel
from datetime import datetime

class Document(BaseModel):
    user_id: str
    title: str
    content: str
    content_hash: str
    status: str = "queued"
    summary: str | None = None
    error: str | None = None
    created_at: datetime = datetime.utcnow()