from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.model_registry import RegisteredModel
from app.schemas.model_registry import RegisteredModelCreate, RegisteredModelStatusUpdate

ALLOWED_MODEL_STATUS_TRANSITIONS = {
    "development": {"candidate", "archived"},
    "candidate": {"validated", "archived"},
    "validated": {"production", "archived"},
    "production": {"archived"},
    "archived": set(),
}


def validate_model_status_transition(current_status: str, next_status: str) -> None:
    allowed = ALLOWED_MODEL_STATUS_TRANSITIONS.get(current_status)
    if allowed is None:
        raise ValueError(f"unsupported current model status: {current_status}")

    if next_status not in ALLOWED_MODEL_STATUS_TRANSITIONS:
        raise ValueError(f"unsupported next model status: {next_status}")

    if next_status not in allowed:
        raise ValueError(f"cannot transition model from {current_status} to {next_status}")


def create_registered_model(db: Session, payload: RegisteredModelCreate) -> RegisteredModel:
    now = datetime.now(UTC)
    model = RegisteredModel(
        project_id=payload.project_id,
        name=payload.name,
        mlflow_model_uri=payload.mlflow_model_uri,
        version=payload.version,
        source_run_id=payload.source_run_id,
        dataset_version_id=payload.dataset_version_id,
        metrics_json=payload.metrics_json,
        status="development",
        submitted_by=payload.submitted_by,
        created_at=now,
        updated_at=now,
    )
    db.add(model)
    db.commit()
    db.refresh(model)
    return model


def get_registered_model(db: Session, model_id: UUID) -> RegisteredModel | None:
    statement = select(RegisteredModel).where(RegisteredModel.id == model_id)
    return db.scalar(statement)


def list_registered_models(
    db: Session,
    *,
    project_id: UUID | None = None,
    limit: int = 100,
) -> list[RegisteredModel]:
    statement = select(RegisteredModel).order_by(RegisteredModel.created_at.desc()).limit(limit)
    if project_id is not None:
        statement = statement.where(RegisteredModel.project_id == project_id)
    return list(db.scalars(statement))


def update_registered_model_status(
    db: Session,
    model: RegisteredModel,
    payload: RegisteredModelStatusUpdate,
) -> RegisteredModel:
    validate_model_status_transition(model.status, payload.status)
    model.status = payload.status
    if payload.status == "production":
        model.approved_by = payload.approved_by
        model.approved_at = datetime.now(UTC)
    model.updated_at = datetime.now(UTC)
    db.add(model)
    db.commit()
    db.refresh(model)
    return model
