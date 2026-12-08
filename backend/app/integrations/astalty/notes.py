from app.integrations.astalty.base import AstaltyProviderBase
from app.integrations.astalty.schemas import AstaltyNotePayload, AstaltySyncResult
from app.models.models import Note


def sync_note_to_astalty(provider: AstaltyProviderBase, note: Note) -> AstaltySyncResult:
    payload = AstaltyNotePayload(
        local_id=note.id,
        title=note.title,
        content=note.content,
        category=note.category,
    )
    return provider.sync_note(payload)
