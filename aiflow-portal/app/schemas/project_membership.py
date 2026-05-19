from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ProjectMembershipCreate(BaseModel):
    project_id: UUID
    user_id: UUID
    role: str
    created_by: UUID | None = None


class ProjectMembershipRead(BaseModel):
    id: UUID
    project_id: UUID
    user_id: UUID
    role: str
    created_by: UUID | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
