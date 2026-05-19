from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import CurrentUserDep, permission_error_to_http
from app.core.database import get_db
from app.core.permissions import PermissionDenied
from app.schemas.audit_event import AuditEventRead
from app.services.audit_events import (
    AuditEventFilters,
    ensure_can_search_audit_events,
    list_audit_events,
)

router = APIRouter(prefix="/audit-events", tags=["audit-events"])


@router.get("", response_model=list[AuditEventRead])
def search_audit_events(
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
    tenant_id: UUID | None = None,
    project_id: UUID | None = None,
    actor_username: str | None = None,
    action: str | None = None,
    resource_type: str | None = None,
    resource_id: str | None = None,
    result: str | None = None,
    limit: int = 100,
) -> list:
    filters = AuditEventFilters(
        tenant_id=tenant_id,
        project_id=project_id,
        actor_username=actor_username,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        result=result,
        limit=limit,
    )
    try:
        ensure_can_search_audit_events(user, filters)
    except PermissionDenied as exc:
        raise permission_error_to_http(exc) from exc

    return list_audit_events(db, filters)
