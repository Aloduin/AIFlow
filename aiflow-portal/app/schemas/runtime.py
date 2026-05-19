from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class RuntimeEnvironmentCreate(BaseModel):
    name: str
    description: str | None = None
    image_digest: str
    cuda_version: str | None = None
    python_version: str | None = None
    pytorch_version: str | None = None
    tensorflow_version: str | None = None
    base_os: str | None = None
    created_by: UUID


class RuntimeEnvironmentRead(BaseModel):
    id: UUID
    name: str
    image_digest: str
    cuda_version: str | None
    python_version: str | None
    pytorch_version: str | None
    tensorflow_version: str | None
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

