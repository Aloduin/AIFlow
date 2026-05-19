from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import CurrentUserDep
from app.core.audit import audit_success
from app.core.database import get_db
from app.schemas.training_job import TrainingJobCreate, TrainingJobRead
from app.services.training_jobs import create_training_job

router = APIRouter(prefix="/training-jobs", tags=["training-jobs"])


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
