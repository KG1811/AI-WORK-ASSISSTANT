from pathlib import Path
from typing import List
import uuid
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.core.database import get_db
from app.models.models import Document, DocumentExtraction, User
from app.schemas.schemas import ApprovalOut, DocumentOut, DocumentQAOut, DocumentQuestionRequest
from app.services.ai.graphs import run_document_qa_workflow, run_document_summary_workflow
from app.services.approval_service import create_approval_request, log_audit
from app.services.pdf_service import extract_pdf_text

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.get("", response_model=List[DocumentOut])
def list_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Document)
        .filter(Document.user_id == current_user.id)
        .order_by(Document.created_at.desc())
        .all()
    )


@router.post("/upload", response_model=DocumentOut, status_code=status.HTTP_201_CREATED)
async def upload_pdf(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    file_bytes = await file.read()
    settings = get_settings()
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(file_bytes) > max_bytes:
        raise HTTPException(status_code=400, detail=f"File exceeds {settings.MAX_UPLOAD_SIZE_MB}MB limit.")

    upload_dir = Path(settings.STORAGE_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)
    safe_name = f"{uuid.uuid4().hex}_{Path(file.filename).name}"
    dest = upload_dir / safe_name
    dest.write_bytes(file_bytes)

    full_text, page_texts, page_count, method = extract_pdf_text(file_bytes)
    ai_res = run_document_summary_workflow(file.filename, full_text)

    doc = Document(
        user_id=current_user.id,
        filename=Path(file.filename).name,
        file_path=str(dest),
        file_size=len(file_bytes),
        page_count=page_count,
        extraction_method=method,
        extracted_text=full_text,
        page_texts=page_texts,
        ai_summary=ai_res["summary"],
        important_dates=ai_res["important_dates"],
        suggested_tasks=ai_res["suggested_tasks"],
        suggested_followups=ai_res["suggested_followups"],
    )
    db.add(doc)
    db.flush()

    for idx, t in enumerate(ai_res["suggested_tasks"]):
        create_approval_request(
            db=db,
            user_id=current_user.id,
            action_type="document_action",
            title=f"Document task: {t}",
            description=f"Extracted from '{doc.filename}'",
            payload={"title": t, "source_type": "document", "source_id": doc.id},
            idempotency_key=f"doc-{doc.id}-task-{idx}",
        )

    log_audit(db, current_user.id, "document_uploaded", "document", doc.id, {"filename": doc.filename, "method": method})
    db.commit()
    db.refresh(doc)
    return doc


@router.post("/{doc_id}/ask", response_model=DocumentQAOut)
def ask_document(
    doc_id: int,
    payload: DocumentQuestionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    doc = db.query(Document).filter(Document.id == doc_id, Document.user_id == current_user.id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    qa_res = run_document_qa_workflow(doc.filename, doc.page_texts or [], payload.question)
    extraction = DocumentExtraction(
        document_id=doc.id,
        question=payload.question,
        answer=qa_res["answer"],
        page_references=qa_res["page_references"],
    )
    db.add(extraction)
    db.commit()
    db.refresh(extraction)
    return extraction


@router.post("/{doc_id}/request-astalty-sync", response_model=ApprovalOut)
def request_document_astalty_sync(
    doc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    doc = db.query(Document).filter(Document.id == doc_id, Document.user_id == current_user.id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return create_approval_request(
        db=db,
        user_id=current_user.id,
        action_type="astalty_sync",
        title=f"Sync document '{doc.filename}' to Astalty",
        description="Requires human approval before external synchronization.",
        payload={"entity_type": "document", "entity_id": doc.id},
        idempotency_key=f"astalty-sync-doc-{doc.id}",
    )
