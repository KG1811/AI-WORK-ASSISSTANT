from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, EmailStr, Field


# --- Auth ---
class UserCreate(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=255)
    password: str = Field(min_length=6, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# --- Settings ---
class UserSettingsUpdate(BaseModel):
    llm_model: Optional[str] = None
    llm_temperature: Optional[str] = None
    auto_extract_tasks: Optional[bool] = None
    retention_days: Optional[int] = None
    notifications_enabled: Optional[bool] = None


class UserSettingsOut(BaseModel):
    llm_model: str
    llm_temperature: str
    auto_extract_tasks: bool
    retention_days: int
    notifications_enabled: bool

    model_config = {"from_attributes": True}


# --- Emails ---
class EmailOut(BaseModel):
    id: int
    provider: str
    sender: str
    recipients: List[str]
    subject: str
    body: str
    received_at: datetime
    category: str
    priority: str
    is_important: bool
    is_processed: bool
    ai_summary: Optional[str] = None
    ai_action_items: List[str] = []
    ai_deadlines: List[str] = []
    suggested_reply: Optional[str] = None
    draft_id: Optional[str] = None
    is_simulated: bool

    model_config = {"from_attributes": True}


class EmailDraftRequest(BaseModel):
    reply_body: str


# --- Tasks ---
class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    description: Optional[str] = None
    priority: str = "medium"
    status: str = "pending"
    due_date: Optional[datetime] = None
    reminder_at: Optional[datetime] = None


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    due_date: Optional[datetime] = None
    reminder_at: Optional[datetime] = None


class TaskOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    priority: str
    status: str
    due_date: Optional[datetime]
    reminder_at: Optional[datetime]
    source_type: str
    source_id: Optional[int]
    is_ai_generated: bool
    is_approved: bool
    astalty_external_id: Optional[str]
    is_simulated: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# --- Notes ---
class NoteCreate(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    content: str = Field(min_length=1)
    category: str = "general"
    tags: List[str] = []
    is_pinned: bool = False
    linked_email_id: Optional[int] = None
    linked_meeting_id: Optional[int] = None
    linked_document_id: Optional[int] = None
    linked_task_id: Optional[int] = None


class NoteUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    is_pinned: Optional[bool] = None


class NoteOut(BaseModel):
    id: int
    title: str
    content: str
    category: str
    tags: List[str]
    is_pinned: bool
    linked_email_id: Optional[int]
    linked_meeting_id: Optional[int]
    linked_document_id: Optional[int]
    linked_task_id: Optional[int]
    ai_summary: Optional[str]
    ai_action_items: List[str]
    astalty_external_id: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# --- Meetings ---
class MeetingCreate(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    provider: str = "manual"
    scheduled_at: Optional[datetime] = None
    duration_minutes: int = 30
    transcript_text: Optional[str] = None
    participants: List[str] = []


class MeetingUpdateSummary(BaseModel):
    ai_summary: Optional[str] = None
    key_points: Optional[List[str]] = None
    decisions: Optional[List[str]] = None
    action_items: Optional[List[str]] = None


class MeetingOut(BaseModel):
    id: int
    provider: str
    title: str
    scheduled_at: datetime
    duration_minutes: int
    status: str
    ai_summary: Optional[str]
    key_points: List[str]
    decisions: List[str]
    action_items: List[str]
    deadlines: List[str]
    suggested_followups: List[str]
    is_simulated: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Documents ---
class DocumentQuestionRequest(BaseModel):
    question: str = Field(min_length=2)


class DocumentOut(BaseModel):
    id: int
    filename: str
    file_size: int
    page_count: int
    extraction_method: str
    ai_summary: Optional[str]
    important_dates: List[str]
    suggested_tasks: List[str]
    suggested_followups: List[str]
    astalty_external_id: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class DocumentQAOut(BaseModel):
    id: int
    question: str
    answer: str
    page_references: List[int]
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Follow-ups ---
class FollowUpCreate(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    source_type: str = "manual"
    source_id: Optional[int] = None


class FollowUpOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    due_date: Optional[datetime]
    status: str
    source_type: str
    source_id: Optional[int]
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Approvals ---
class ApprovalOut(BaseModel):
    id: int
    action_type: str
    title: str
    description: Optional[str]
    payload: Dict[str, Any]
    status: str
    idempotency_key: str
    result: Optional[Dict[str, Any]]
    error_message: Optional[str]
    reviewed_at: Optional[datetime]
    executed_at: Optional[datetime]
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Audit Logs ---
class AuditLogOut(BaseModel):
    id: int
    action: str
    entity_type: str
    entity_id: Optional[int]
    details: Dict[str, Any]
    created_at: datetime

    model_config = {"from_attributes": True}
