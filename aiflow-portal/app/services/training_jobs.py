from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.training_job import TrainingJob
from app.schemas.training_job import TrainingJobCreate, TrainingJobStatusUpdate

SUPPORTED_NETWORK_PROFILES = {"offline", "mirror-only", "proxy-approved", "admin-debug"}
ALLOWED_STATUS_TRANSITIONS = {
    "queued": {"running", "failed", "canceled"},
    "running": {"succeeded", "failed", "canceled"},
    "succeeded": set(),
    "failed": set(),
    "canceled": set(),
}


def validate_network_profile(network_profile: str) -> None:
    if network_profile not in SUPPORTED_NETWORK_PROFILES:
        raise ValueError(f"unsupported network profile: {network_profile}")


def validate_status_transition(current_status: str, next_status: str) -> None:
    allowed = ALLOWED_STATUS_TRANSITIONS.get(current_status)
    if allowed is None:
        raise ValueError(f"unsupported current status: {current_status}")

    if next_status not in ALLOWED_STATUS_TRANSITIONS:
        raise ValueError(f"unsupported next status: {next_status}")

    if next_status not in allowed:
        raise ValueError(f"cannot transition training job from {current_status} to {next_status}")


def create_training_job(db: Session, payload: TrainingJobCreate) -> TrainingJob:
    validate_network_profile(payload.network_profile)
    now = datetime.now(UTC)
    job = TrainingJob(
        project_id=payload.project_id,
        name=payload.name,
        submitted_by=payload.submitted_by,
        git_repo=payload.git_repo,
        git_commit=payload.git_commit,
        image_digest=payload.image_digest,
        dataset_version_id=payload.dataset_version_id,
        runtime_environment_id=payload.runtime_environment_id,
        network_profile=payload.network_profile,
        command=payload.command,
        parameters_json=payload.parameters_json,
        gpu_count=payload.gpu_count,
        cpu_limit=payload.cpu_limit,
        memory_limit=payload.memory_limit,
        status="queued",
        created_at=now,
        updated_at=now,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def get_training_job(db: Session, job_id: UUID) -> TrainingJob | None:
    statement = select(TrainingJob).where(TrainingJob.id == job_id)
    return db.scalar(statement)


def list_training_jobs(db: Session, limit: int = 100) -> list[TrainingJob]:
    statement = select(TrainingJob).order_by(TrainingJob.created_at.desc()).limit(limit)
    return list(db.scalars(statement))


def update_training_job_status(
    db: Session,
    job: TrainingJob,
    payload: TrainingJobStatusUpdate,
) -> TrainingJob:
    validate_status_transition(job.status, payload.status)
    job.status = payload.status
    if payload.mlflow_run_id is not None:
        job.mlflow_run_id = payload.mlflow_run_id
    if payload.log_url is not None:
        job.log_url = payload.log_url
    job.updated_at = datetime.now(UTC)
    db.add(job)
    db.commit()
    db.refresh(job)
    return job

