from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class AstaltyTaskPayload(BaseModel):
    local_id: int
    title: str
    description: Optional[str] = None
    priority: str = "medium"
    status: str = "pending"
    due_date: Optional[datetime] = None


class AstaltyNotePayload(BaseModel):
    local_id: int
    title: str
    content: str
    category: str = "general"


class AstaltyDocumentPayload(BaseModel):
    local_id: int
    filename: str
    ai_summary: Optional[str] = None


class AstaltySyncResult(BaseModel):
    success: bool
    external_id: Optional[str] = None
    mode: str  # mock or live
    is_simulated: bool = True
    message: str
