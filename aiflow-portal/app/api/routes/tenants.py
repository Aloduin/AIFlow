from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import CurrentUserDep
from app.core.audit import audit_success
from app.core.database import get_db
from app.schemas.tenant import TenantCreate, TenantRead
from app.services.tenants import create_tenant

router = APIRouter(prefix="/tenants", tags=["tenants"])


@router.post("", response_model=TenantRead)
def create_tenant_route(
    payload: TenantCreate,
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
):
    tenant = create_tenant(db, payload)
    audit_success(
        db,
        user,
        action="tenant.create",
        resource_type="tenant",
        resource_id=str(tenant.id),
        metadata={"slug": tenant.slug},
    )
    return tenant

