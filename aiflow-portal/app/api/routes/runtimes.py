from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import CurrentUserDep
from app.core.audit import audit_success
from app.core.database import get_db
from app.schemas.common import Page
from app.schemas.runtime import RuntimeEnvironmentCreate, RuntimeEnvironmentRead
from app.services.runtimes import create_runtime_environment, list_runtime_environments

router = APIRouter(prefix="/runtime-environments", tags=["runtime-environments"])


@router.get("", response_model=Page[RuntimeEnvironmentRead])
def list_runtime_environments_route(
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
    limit: int = Query(100, ge=1, le=500),
):
    _ = user
    items = list_runtime_environments(db, limit=limit)
    return Page(items=items, limit=limit, count=len(items))


@router.post("", response_model=RuntimeEnvironmentRead)
def create_runtime_route(
    payload: RuntimeEnvironmentCreate,
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
):
    runtime = create_runtime_environment(db, payload)
    audit_success(
        db,
        user,
        action="runtime.create",
        resource_type="runtime_environment",
        resource_id=str(runtime.id),
        metadata={"image_digest": runtime.image_digest},
    )
    return runtime

