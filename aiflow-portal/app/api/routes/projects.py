from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import CurrentUserDep
from app.core.audit import audit_success
from app.core.database import get_db
from app.schemas.common import Page
from app.schemas.project import ProjectCreate, ProjectRead
from app.services.projects import create_project, list_projects

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("", response_model=Page[ProjectRead])
def list_projects_route(
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
    limit: int = Query(100, ge=1, le=500),
):
    _ = user
    items = list_projects(db, limit=limit)
    return Page(items=items, limit=limit, count=len(items))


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
