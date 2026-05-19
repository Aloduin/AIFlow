from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class AuditEventRead(BaseModel):
    id: UUID
    event_time: datetime
    actor_username: str
    tenant_id: UUID | None
    project_id: UUID | None
    action: str
    resource_type: str
    resource_id: str
    source_ip: str | None
    vpn_user: str | None
    device_id: str | None
    result: str
    metadata_json: dict

    model_config = ConfigDict(from_attributes=True)

