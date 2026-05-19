from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import CurrentUserDep
from app.core.database import get_db
from app.schemas.audit_event import AuditEventRead
from app.services.audit_events import list_audit_events

router = APIRouter(prefix="/audit-events", tags=["audit-events"])


@router.get("", response_model=list[AuditEventRead])
def search_audit_events(
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
    limit: int = 100,
) -> list:
    _ = user
    return list_audit_events(db, limit=limit)
