from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.tenant import Tenant
from app.schemas.tenant import TenantCreate


def create_tenant(db: Session, payload: TenantCreate, created_by=None) -> Tenant:
    now = datetime.now(UTC)
    tenant = Tenant(
        name=payload.name,
        slug=payload.slug,
        description=payload.description,
        status="active",
        created_by=created_by,
        created_at=now,
        updated_at=now,
    )
    db.add(tenant)
    db.commit()
    db.refresh(tenant)
    return tenant


def list_tenants(db: Session, limit: int = 100) -> list[Tenant]:
    statement = select(Tenant).order_by(Tenant.created_at.desc()).limit(limit)
    return list(db.scalars(statement))

