from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import CurrentUserDep
from app.core.audit import audit_success
from app.core.database import get_db
from app.schemas.project import ProjectCreate, ProjectRead
from app.services.projects import create_project

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("", response_model=ProjectRead)
def create_project_route(
    payload: ProjectCreate,
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
):
    project = create_project(db, payload)
    audit_success(
        db,
        user,
        action="project.create",
        resource_type="project",
        resource_id=str(project.id),
        metadata={"slug": project.slug, "s3_prefix": project.s3_prefix},
    )
    return project
