import fitz
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, get_db
from app.integrations.astalty.client import LiveAstaltyClient
from app.integrations.astalty.exceptions import AstaltyDuplicateSyncError, AstaltyNotConfiguredError
from app.integrations.astalty.schemas import AstaltyTaskPayload
from app.integrations.astalty.sync import execute_astalty_sync
from app.main import app

TEST_DB_URL = "sqlite:///./test_ai_assistant.db"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="module", autouse=True)
def setup_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def auth_headers(client):
    res = client.post("/api/v1/auth/demo-login")
    assert res.status_code == 200
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_unauthorized_access_blocked(client):
    res = client.get("/api/v1/tasks")
    assert res.status_code == 401


def test_register_and_login(client):
    reg = client.post("/api/v1/auth/register", json={
        "email": "testuser@example.com",
        "full_name": "Test User",
        "password": "Password123!",
    })
    assert reg.status_code == 201
    login = client.post("/api/v1/auth/login", json={
        "email": "testuser@example.com",
        "password": "Password123!",
    })
    assert login.status_code == 200
    assert "access_token" in login.json()


def test_email_processing_and_approval_workflow(client, auth_headers):
    emails = client.get("/api/v1/emails", headers=auth_headers).json()
    assert len(emails) >= 1
    email_id = emails[0]["id"]

    proc = client.post(f"/api/v1/emails/{email_id}/process", headers=auth_headers)
    assert proc.status_code == 200
    assert proc.json()["is_processed"] is True
    assert proc.json()["ai_summary"]

    approvals = client.get("/api/v1/approvals?status=pending", headers=auth_headers).json()
    assert len(approvals) >= 1
    app_id = approvals[0]["id"]

    approved = client.post(f"/api/v1/approvals/{app_id}/approve", headers=auth_headers)
    assert approved.status_code == 200
    assert approved.json()["status"] == "completed"

    # Duplicate execution prevention
    dup = client.post(f"/api/v1/approvals/{app_id}/approve", headers=auth_headers)
    assert dup.status_code == 400


def test_task_crud_and_astalty_mock_sync(client, auth_headers):
    create = client.post("/api/v1/tasks", headers=auth_headers, json={
        "title": "Test Astalty Sync Task",
        "priority": "high",
    })
    assert create.status_code == 201
    task_id = create.json()["id"]

    sync_req = client.post(f"/api/v1/tasks/{task_id}/request-astalty-sync", headers=auth_headers)
    assert sync_req.status_code == 200
    app_id = sync_req.json()["id"]

    exec_res = client.post(f"/api/v1/approvals/{app_id}/approve", headers=auth_headers)
    assert exec_res.status_code == 200
    assert exec_res.json()["status"] == "completed"
    assert exec_res.json()["result"]["is_simulated"] is True


def test_astalty_missing_credentials_and_duplicate_prevention():
    live = LiveAstaltyClient(api_key=None, base_url=None)
    health = live.health_check()
    assert health["connected"] is False

    with pytest.raises(AstaltyNotConfiguredError):
        live.sync_task(AstaltyTaskPayload(local_id=1, title="Test"))

    db = TestingSessionLocal()
    try:
        from app.models.models import Task
        t = Task(user_id=1, title="Dup Sync Test", priority="medium", status="pending")
        db.add(t)
        db.commit()
        db.refresh(t)
        execute_astalty_sync(db, user_id=1, entity_type="task", entity_id=t.id, idempotency_key="dup-key-test")
        with pytest.raises(AstaltyDuplicateSyncError):
            execute_astalty_sync(db, user_id=1, entity_type="task", entity_id=t.id, idempotency_key="dup-key-test")
    finally:
        db.close()


def test_notes_crud_and_summarize(client, auth_headers):
    res = client.post("/api/v1/notes", headers=auth_headers, json={
        "title": "Sprint Planning",
        "content": "Finalize API endpoints and frontend dashboard.",
        "category": "engineering",
        "tags": ["sprint"],
    })
    assert res.status_code == 201
    note_id = res.json()["id"]

    summ = client.post(f"/api/v1/notes/{note_id}/summarize", headers=auth_headers)
    assert summ.status_code == 200
    assert summ.json()["ai_summary"] is not None


def test_pdf_upload_extraction_and_qa(client, auth_headers):
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Project Phoenix deadline is December 15, 2026. Budget is $50,000.")
    pdf_bytes = doc.tobytes()
    doc.close()

    up = client.post(
        "/api/v1/documents/upload",
        headers=auth_headers,
        files={"file": ("phoenix_plan.pdf", pdf_bytes, "application/pdf")},
    )
    assert up.status_code == 201
    doc_id = up.json()["id"]
    assert up.json()["page_count"] == 1

    qa = client.post(
        f"/api/v1/documents/{doc_id}/ask",
        headers=auth_headers,
        json={"question": "What is the deadline for Project Phoenix?"},
    )
    assert qa.status_code == 200
    assert "answer" in qa.json()


def test_meeting_processing_and_followups(client, auth_headers):
    meetings = client.get("/api/v1/meetings", headers=auth_headers).json()
    assert len(meetings) >= 1
    m_id = meetings[0]["id"]

    proc = client.post(f"/api/v1/meetings/{m_id}/process", headers=auth_headers)
    assert proc.status_code == 200
    assert proc.json()["ai_summary"] is not None

    fus = client.get("/api/v1/followups", headers=auth_headers)
    assert fus.status_code == 200


def test_dashboard_and_audit_logs(client, auth_headers):
    dash = client.get("/api/v1/dashboard/metrics", headers=auth_headers)
    assert dash.status_code == 200
    assert "emails_total" in dash.json()

    logs = client.get("/api/v1/audit-logs", headers=auth_headers)
    assert logs.status_code == 200
    assert len(logs.json()) >= 1
