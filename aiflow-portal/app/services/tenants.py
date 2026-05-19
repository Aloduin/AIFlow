from datetime import UTC, datetime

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

