from app.integrations.astalty.base import AstaltyProviderBase
from app.integrations.astalty.schemas import AstaltySyncResult, AstaltyTaskPayload
from app.models.models import Task


def sync_task_to_astalty(provider: AstaltyProviderBase, task: Task) -> AstaltySyncResult:
    payload = AstaltyTaskPayload(
        local_id=task.id,
        title=task.title,
        description=task.description,
        priority=task.priority,
        status=task.status,
        due_date=task.due_date,
    )
    return provider.sync_task(payload)
