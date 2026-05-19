from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models.training_job import TrainingJob
from app.schemas.training_job import TrainingJobCreate

SUPPORTED_NETWORK_PROFILES = {"offline", "mirror-only", "proxy-approved", "admin-debug"}


def validate_network_profile(network_profile: str) -> None:
    if network_profile not in SUPPORTED_NETWORK_PROFILES:
        raise ValueError(f"unsupported network profile: {network_profile}")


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

