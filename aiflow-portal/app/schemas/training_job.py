from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TrainingJobCreate(BaseModel):
    project_id: UUID
    name: str
    submitted_by: UUID
    git_repo: str
    git_commit: str
    image_digest: str
    dataset_version_id: UUID | None = None
    runtime_environment_id: UUID | None = None
    network_profile: str = "offline"
    command: str
    parameters_json: dict = Field(default_factory=dict)
    gpu_count: int = 1
    cpu_limit: str | None = None
    memory_limit: str | None = None


class TrainingJobStatusUpdate(BaseModel):
    status: str
    mlflow_run_id: str | None = None
    log_url: str | None = None


class TrainingJobRead(BaseModel):
    id: UUID
    project_id: UUID
    name: str
    git_repo: str
    git_commit: str
    image_digest: str
    network_profile: str
    command: str
    status: str
    mlflow_run_id: str | None
    log_url: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

