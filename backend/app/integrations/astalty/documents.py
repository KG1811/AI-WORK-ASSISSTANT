from app.integrations.astalty.base import AstaltyProviderBase
from app.integrations.astalty.schemas import AstaltyDocumentPayload, AstaltySyncResult
from app.models.models import Document


def sync_document_to_astalty(provider: AstaltyProviderBase, doc: Document) -> AstaltySyncResult:
    payload = AstaltyDocumentPayload(
        local_id=doc.id,
        filename=doc.filename,
        ai_summary=doc.ai_summary,
    )
    return provider.sync_document(payload)
