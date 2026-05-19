from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import CurrentUserDep
from app.core.audit import audit_success
from app.core.database import get_db
from app.schemas.common import Page
from app.schemas.model_registry import (
    RegisteredModelCreate,
    RegisteredModelRead,
    RegisteredModelStatusUpdate,
)
from app.services.model_registry import (
    create_registered_model,
    get_registered_model,
    list_registered_models,
    update_registered_model_status,
)

router = APIRouter(prefix="/models", tags=["models"])


@router.get("", response_model=Page[RegisteredModelRead])
def list_models_route(
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
    project_id: UUID | None = None,
    limit: int = Query(100, ge=1, le=500),
):
    _ = user
    items = list_registered_models(db, project_id=project_id, limit=limit)
    return Page(items=items, limit=limit)


@router.post("", response_model=RegisteredModelRead)
def create_model_route(
    payload: RegisteredModelCreate,
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
):
    model = create_registered_model(db, payload)
    audit_success(
        db,
        user,
        action="model.register",
        resource_type="registered_model",
        resource_id=str(model.id),
        project_id=model.project_id,
        metadata={
            "name": model.name,
            "version": model.version,
            "mlflow_model_uri": model.mlflow_model_uri,
            "source_run_id": model.source_run_id,
        },
    )
    return model


@router.patch("/{model_id}/status", response_model=RegisteredModelRead)
def update_model_status_route(
    model_id: UUID,
    payload: RegisteredModelStatusUpdate,
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
):
    model = get_registered_model(db, model_id)
    if model is None:
        raise HTTPException(status_code=404, detail="registered model not found")

    previous_status = model.status
    try:
        updated = update_registered_model_status(db, model, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    action = "model.status.update"
    if updated.status == "production":
        action = "model.approve"
    elif updated.status == "archived":
        action = "model.archive"

    audit_success(
        db,
        user,
        action=action,
        resource_type="registered_model",
        resource_id=str(updated.id),
        project_id=updated.project_id,
        metadata={
            "from_status": previous_status,
            "to_status": updated.status,
            "approved_by": str(updated.approved_by) if updated.approved_by else None,
        },
    )
    return updated
