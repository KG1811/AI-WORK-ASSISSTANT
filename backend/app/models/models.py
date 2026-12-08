from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.core.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    settings = relationship("UserSettings", back_populates="user", uselist=False, cascade="all, delete-orphan")


class UserSettings(Base):
    __tablename__ = "user_settings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    llm_model = Column(String(100), default="gpt-4o-mini")
    llm_temperature = Column(String(10), default="0.2")
    auto_extract_tasks = Column(Boolean, default=True)
    retention_days = Column(Integer, default=90)
    notifications_enabled = Column(Boolean, default=True)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="settings")


class ConnectedAccount(Base):
    __tablename__ = "connected_accounts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    provider = Column(String(50), nullable=False)  # gmail, outlook, teams, google_meet, zoom
    account_email = Column(String(255), nullable=True)
    status = Column(String(50), default="disconnected")  # connected, mock, disconnected, error
    encrypted_access_token = Column(Text, nullable=True)
    encrypted_refresh_token = Column(Text, nullable=True)
    token_expires_at = Column(DateTime(timezone=True), nullable=True)
    scopes = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class IntegrationConfig(Base):
    __tablename__ = "integration_configs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    provider = Column(String(50), nullable=False)  # astalty, gmail, outlook, teams, google_meet, zoom
    mode = Column(String(20), default="mock")  # mock, live
    enabled = Column(Boolean, default=False)
    base_url = Column(String(500), nullable=True)
    encrypted_api_key = Column(Text, nullable=True)
    status = Column(String(50), default="not_connected")
    last_error = Column(Text, nullable=True)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class Email(Base):
    __tablename__ = "emails"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    provider = Column(String(50), default="gmail")  # gmail, outlook
    external_id = Column(String(255), index=True, nullable=True)
    sender = Column(String(255), nullable=False)
    recipients = Column(JSON, default=list)
    subject = Column(String(500), nullable=False)
    body = Column(Text, nullable=False)
    received_at = Column(DateTime(timezone=True), default=utcnow)
    category = Column(String(100), default="general")
    priority = Column(String(20), default="medium")  # low, medium, high, urgent
    is_important = Column(Boolean, default=False)
    is_processed = Column(Boolean, default=False)
    ai_summary = Column(Text, nullable=True)
    ai_action_items = Column(JSON, default=list)
    ai_deadlines = Column(JSON, default=list)
    suggested_reply = Column(Text, nullable=True)
    draft_id = Column(String(255), nullable=True)
    is_simulated = Column(Boolean, default=False)

    attachments = relationship("EmailAttachment", back_populates="email", cascade="all, delete-orphan")


class EmailAttachment(Base):
    __tablename__ = "email_attachments"

    id = Column(Integer, primary_key=True, index=True)
    email_id = Column(Integer, ForeignKey("emails.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    content_type = Column(String(100), nullable=True)
    size_bytes = Column(Integer, default=0)
    storage_path = Column(String(500), nullable=True)

    email = relationship("Email", back_populates="attachments")


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    priority = Column(String(20), default="medium")  # low, medium, high, urgent
    status = Column(String(30), default="pending")  # pending, in_progress, completed, cancelled
    due_date = Column(DateTime(timezone=True), nullable=True)
    reminder_at = Column(DateTime(timezone=True), nullable=True)
    source_type = Column(String(50), default="manual")  # manual, email, meeting, document, note
    source_id = Column(Integer, nullable=True)
    is_ai_generated = Column(Boolean, default=False)
    is_approved = Column(Boolean, default=True)
    astalty_external_id = Column(String(255), nullable=True)
    is_simulated = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class Note(Base):
    __tablename__ = "notes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    title = Column(String(500), nullable=False)
    content = Column(Text, nullable=False)
    category = Column(String(100), default="general")
    tags = Column(JSON, default=list)
    is_pinned = Column(Boolean, default=False)
    linked_email_id = Column(Integer, ForeignKey("emails.id"), nullable=True)
    linked_meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=True)
    linked_document_id = Column(Integer, ForeignKey("documents.id"), nullable=True)
    linked_task_id = Column(Integer, ForeignKey("tasks.id"), nullable=True)
    ai_summary = Column(Text, nullable=True)
    ai_action_items = Column(JSON, default=list)
    astalty_external_id = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class Meeting(Base):
    __tablename__ = "meetings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    provider = Column(String(50), default="manual")  # teams, google_meet, zoom, manual
    external_id = Column(String(255), nullable=True)
    title = Column(String(500), nullable=False)
    scheduled_at = Column(DateTime(timezone=True), default=utcnow)
    duration_minutes = Column(Integer, default=30)
    status = Column(String(30), default="scheduled")  # scheduled, completed, cancelled
    ai_summary = Column(Text, nullable=True)
    key_points = Column(JSON, default=list)
    decisions = Column(JSON, default=list)
    action_items = Column(JSON, default=list)
    deadlines = Column(JSON, default=list)
    suggested_followups = Column(JSON, default=list)
    is_simulated = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    participants = relationship("MeetingParticipant", back_populates="meeting", cascade="all, delete-orphan")
    transcript = relationship("Transcript", back_populates="meeting", uselist=False, cascade="all, delete-orphan")


class MeetingParticipant(Base):
    __tablename__ = "meeting_participants"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=True)

    meeting = relationship("Meeting", back_populates="participants")


class Transcript(Base):
    __tablename__ = "transcripts"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), unique=True, nullable=False)
    content = Column(Text, nullable=False)
    source = Column(String(50), default="manual")  # provider, manual, whisper_audio
    audio_path = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    meeting = relationship("Meeting", back_populates="transcript")


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer, default=0)
    page_count = Column(Integer, default=0)
    extraction_method = Column(String(50), default="pymupdf")  # pymupdf, ocr_fallback
    extracted_text = Column(Text, nullable=True)
    page_texts = Column(JSON, default=list)
    ai_summary = Column(Text, nullable=True)
    important_dates = Column(JSON, default=list)
    suggested_tasks = Column(JSON, default=list)
    suggested_followups = Column(JSON, default=list)
    astalty_external_id = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    extractions = relationship("DocumentExtraction", back_populates="document", cascade="all, delete-orphan")


class DocumentExtraction(Base):
    __tablename__ = "document_extractions"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    page_references = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    document = relationship("Document", back_populates="extractions")


class FollowUp(Base):
    __tablename__ = "follow_ups"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    due_date = Column(DateTime(timezone=True), nullable=True)
    reminder_at = Column(DateTime(timezone=True), nullable=True)
    status = Column(String(30), default="pending")  # pending, completed, overdue
    source_type = Column(String(50), default="manual")  # email, meeting, document, task, manual
    source_id = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class Approval(Base):
    __tablename__ = "approvals"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    action_type = Column(String(100), nullable=False)
    # create_task, update_note, create_email_draft, meeting_action, document_action, astalty_sync, external_notification
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    payload = Column(JSON, default=dict)
    status = Column(String(30), default="pending")
    # pending, approved, rejected, executing, completed, failed
    idempotency_key = Column(String(255), unique=True, index=True, nullable=False)
    result = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    executed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    action = Column(String(100), nullable=False)
    entity_type = Column(String(100), nullable=False)
    entity_id = Column(Integer, nullable=True)
    details = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class SyncJob(Base):
    __tablename__ = "sync_jobs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    provider = Column(String(50), default="astalty")
    mode = Column(String(20), default="mock")
    entity_type = Column(String(50), nullable=False)  # task, note, document
    entity_id = Column(Integer, nullable=False)
    external_id = Column(String(255), nullable=True)
    status = Column(String(30), default="pending")  # pending, completed, failed, skipped_duplicate
    idempotency_key = Column(String(255), unique=True, index=True, nullable=False)
    error_message = Column(Text, nullable=True)
    is_simulated = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    completed_at = Column(DateTime(timezone=True), nullable=True)
