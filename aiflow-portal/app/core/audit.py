from sqlalchemy.orm import Session
from uuid import UUID

from app.core.security import CurrentUser
from app.models.audit_event import AuditEvent
from app.services.audit_events import build_audit_event, record_audit_event


def audit_success(
    db: Session,
    user: CurrentUser,
    *,
    action: str,
    resource_type: str,
    resource_id: str,
    tenant_id: UUID | None = None,
    project_id: UUID | None = None,
    metadata: dict | None = None,
) -> AuditEvent:
    event = build_audit_event(
        actor_username=user.username,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        tenant_id=tenant_id,
        project_id=project_id,
        result="success",
        metadata=metadata,
    )
    return record_audit_event(db, event)

