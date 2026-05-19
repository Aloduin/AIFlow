from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class RegisteredModelCreate(BaseModel):
    project_id: UUID
    name: str
    mlflow_model_uri: str
    version: str
    source_run_id: str | None = None
    dataset_version_id: UUID | None = None
    metrics_json: dict = Field(default_factory=dict)
    submitted_by: UUID


class RegisteredModelStatusUpdate(BaseModel):
    status: str
    approved_by: UUID | None = None


class RegisteredModelRead(BaseModel):
    id: UUID
    project_id: UUID
    name: str
    mlflow_model_uri: str
    version: str
    source_run_id: str | None
    dataset_version_id: UUID | None
    metrics_json: dict
    status: str
    submitted_by: UUID
    approved_by: UUID | None
    approved_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
