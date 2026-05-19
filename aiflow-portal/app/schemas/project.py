from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ProjectCreate(BaseModel):
    tenant_id: UUID
    tenant_slug: str
    name: str
    slug: str
    description: str | None = None


class ProjectRead(BaseModel):
    id: UUID
    tenant_id: UUID
    name: str
    slug: str
    description: str | None
    status: str
    s3_prefix: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

