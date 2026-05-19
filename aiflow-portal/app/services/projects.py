from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.project import Project
from app.schemas.project import ProjectCreate


def build_project_s3_prefix(tenant_slug: str, project_slug: str) -> str:
    return f"tenants/{tenant_slug}/projects/{project_slug}/"


def create_project(db: Session, payload: ProjectCreate, created_by=None) -> Project:
    now = datetime.now(UTC)
    project = Project(
        tenant_id=payload.tenant_id,
        name=payload.name,
        slug=payload.slug,
        description=payload.description,
        status="active",
        s3_prefix=build_project_s3_prefix(payload.tenant_slug, payload.slug),
        created_by=created_by,
        created_at=now,
        updated_at=now,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def list_projects(db: Session, limit: int = 100) -> list[Project]:
    statement = select(Project).order_by(Project.created_at.desc()).limit(limit)
    return list(db.scalars(statement))

