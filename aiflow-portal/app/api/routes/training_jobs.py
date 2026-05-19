from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import CurrentUserDep
from app.core.audit import audit_success
from app.core.database import get_db
from app.schemas.common import Page
from app.schemas.training_job import TrainingJobCreate, TrainingJobRead, TrainingJobStatusUpdate
from app.services.training_jobs import (
    create_training_job,
    get_training_job,
    list_training_jobs,
    update_training_job_status,
)

router = APIRouter(prefix="/training-jobs", tags=["training-jobs"])


@router.get("", response_model=Page[TrainingJobRead])
def list_training_jobs_route(
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
    limit: int = Query(100, ge=1, le=500),
):
    _ = user
    items = list_training_jobs(db, limit=limit)
    return Page(items=items, limit=limit, count=len(items))


@router.post("", response_model=TrainingJobRead)
def create_training_job_route(
    payload: TrainingJobCreate,
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
):
    try:
        job = create_training_job(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    audit_success(
        db,
        user,
        action="job.submit",
        resource_type="training_job",
        resource_id=str(job.id),
        metadata={
            "git_commit": job.git_commit,
            "image_digest": job.image_digest,
            "network_profile": job.network_profile,
        },
    )
    return job


@router.patch("/{job_id}/status", response_model=TrainingJobRead)
def update_training_job_status_route(
    job_id: UUID,
    payload: TrainingJobStatusUpdate,
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
):
    job = get_training_job(db, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="training job not found")

    previous_status = job.status
    try:
        updated = update_training_job_status(db, job, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    audit_success(
        db,
        user,
        action="job.status.update",
        resource_type="training_job",
        resource_id=str(updated.id),
        project_id=updated.project_id,
        metadata={
            "from_status": previous_status,
            "to_status": updated.status,
            "mlflow_run_id": updated.mlflow_run_id,
            "log_url": updated.log_url,
        },
    )
    return updated
