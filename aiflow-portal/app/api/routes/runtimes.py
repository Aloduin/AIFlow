from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import CurrentUserDep
from app.core.audit import audit_success
from app.core.database import get_db
from app.schemas.runtime import RuntimeEnvironmentCreate, RuntimeEnvironmentRead
from app.services.runtimes import create_runtime_environment

router = APIRouter(prefix="/runtime-environments", tags=["runtime-environments"])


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

