from datetime import UTC, datetime
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.permissions import PermissionDenied, is_platform_admin
from app.core.security import CurrentUser
from app.models.audit_event import AuditEvent


@dataclass(frozen=True)
class AuditEventFilters:
    tenant_id: UUID | None = None
    project_id: UUID | None = None
    actor_username: str | None = None
    action: str | None = None
    resource_type: str | None = None
    resource_id: str | None = None
    result: str | None = None
    limit: int = 100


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


def ensure_can_search_audit_events(user: CurrentUser, filters: AuditEventFilters) -> None:
    if is_platform_admin(user):
        return

    if filters.project_id is None:
        raise PermissionDenied("project scope is required for audit search")


def list_audit_events(
    db: Session,
    filters: AuditEventFilters | None = None,
    *,
    limit: int | None = None,
) -> list[AuditEvent]:
    if filters is None:
        filters = AuditEventFilters(limit=limit or 100)
    elif limit is not None:
        filters = AuditEventFilters(
            tenant_id=filters.tenant_id,
            project_id=filters.project_id,
            actor_username=filters.actor_username,
            action=filters.action,
            resource_type=filters.resource_type,
            resource_id=filters.resource_id,
            result=filters.result,
            limit=limit,
        )

    statement = select(AuditEvent)
    if filters.tenant_id is not None:
        statement = statement.where(AuditEvent.tenant_id == filters.tenant_id)
    if filters.project_id is not None:
        statement = statement.where(AuditEvent.project_id == filters.project_id)
    if filters.actor_username is not None:
        statement = statement.where(AuditEvent.actor_username == filters.actor_username)
    if filters.action is not None:
        statement = statement.where(AuditEvent.action == filters.action)
    if filters.resource_type is not None:
        statement = statement.where(AuditEvent.resource_type == filters.resource_type)
    if filters.resource_id is not None:
        statement = statement.where(AuditEvent.resource_id == filters.resource_id)
    if filters.result is not None:
        statement = statement.where(AuditEvent.result == filters.result)

    statement = statement.order_by(AuditEvent.event_time.desc()).limit(filters.limit)
    return list(db.scalars(statement))

