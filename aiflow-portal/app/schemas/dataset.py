from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class DatasetCreate(BaseModel):
    project_id: UUID
    name: str
    description: str | None = None
    sensitivity_level: str
    owner_id: UUID


class DatasetVersionCreate(BaseModel):
    dataset_id: UUID
    version: str
    data_class: str
    storage_uri: str
    created_by: UUID


class DatasetRead(BaseModel):
    id: UUID
    project_id: UUID
    name: str
    description: str | None
    sensitivity_level: str
    owner_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

