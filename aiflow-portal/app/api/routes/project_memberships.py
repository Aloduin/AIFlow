from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import CurrentUserDep
from app.core.audit import audit_success
from app.core.database import get_db
from app.schemas.common import Page
from app.schemas.project_membership import ProjectMembershipCreate, ProjectMembershipRead
from app.services.project_memberships import (
    create_project_membership,
    list_project_memberships,
)

router = APIRouter(prefix="/project-memberships", tags=["project-memberships"])


@router.get("", response_model=Page[ProjectMembershipRead])
def list_project_memberships_route(
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
    project_id: UUID | None = None,
    limit: int = Query(100, ge=1, le=500),
):
    _ = user
    items = list_project_memberships(db, project_id=project_id, limit=limit)
    return Page(items=items, limit=limit)


@router.post("", response_model=ProjectMembershipRead)
def create_project_membership_route(
    payload: ProjectMembershipCreate,
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
):
    try:
        membership = create_project_membership(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    audit_success(
        db,
        user,
        action="project.member.add",
        resource_type="project_membership",
        resource_id=str(membership.id),
        project_id=membership.project_id,
        metadata={
            "user_id": str(membership.user_id),
            "role": membership.role,
        },
    )
    return membership
