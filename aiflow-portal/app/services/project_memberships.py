from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.project import ProjectMembership
from app.schemas.project_membership import ProjectMembershipCreate

SUPPORTED_PROJECT_ROLES = {"admins", "researchers", "annotators", "auditors"}


def validate_project_role(role: str) -> None:
    if role not in SUPPORTED_PROJECT_ROLES:
        raise ValueError(f"unsupported project role: {role}")


def create_project_membership(
    db: Session,
    payload: ProjectMembershipCreate,
) -> ProjectMembership:
    validate_project_role(payload.role)
    membership = ProjectMembership(
        project_id=payload.project_id,
        user_id=payload.user_id,
        role=payload.role,
        created_by=payload.created_by,
        created_at=datetime.now(UTC),
    )
    db.add(membership)
    db.commit()
    db.refresh(membership)
    return membership


def list_project_memberships(
    db: Session,
    *,
    project_id: UUID | None = None,
    limit: int = 100,
) -> list[ProjectMembership]:
    statement = select(ProjectMembership).order_by(ProjectMembership.created_at.desc()).limit(limit)
    if project_id is not None:
        statement = statement.where(ProjectMembership.project_id == project_id)
    return list(db.scalars(statement))
