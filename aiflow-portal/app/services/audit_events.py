from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.audit_event import AuditEvent


def build_audit_event(
    *,
    actor_username: str,
    action: str,
    resource_type: str,
    resource_id: str,
    result: str,
    tenant_id: UUID | None = None,
    project_id: UUID | None = None,
    source_ip: str | None = None,
    vpn_user: str | None = None,
    device_id: str | None = None,
    metadata: dict | None = None,
) -> AuditEvent:
    now = datetime.now(UTC)
    return AuditEvent(
        event_time=now,
        actor_username=actor_username,
        tenant_id=tenant_id,
        project_id=project_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        source_ip=source_ip,
        vpn_user=vpn_user,
        device_id=device_id,
        result=result,
        metadata_json=metadata or {},
        created_at=now,
    )


def record_audit_event(db: Session, event: AuditEvent) -> AuditEvent:
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def list_audit_events(db: Session, limit: int = 100) -> list[AuditEvent]:
    statement = select(AuditEvent).order_by(AuditEvent.event_time.desc()).limit(limit)
    return list(db.scalars(statement))

