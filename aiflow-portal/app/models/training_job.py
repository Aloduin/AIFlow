import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class TrainingJob(Base):
    __tablename__ = "training_jobs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    submitted_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    git_repo: Mapped[str] = mapped_column(String(1024), nullable=False)
    git_commit: Mapped[str] = mapped_column(String(80), nullable=False)
    image_digest: Mapped[str] = mapped_column(String(512), nullable=False)
    dataset_version_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("dataset_versions.id")
    )
    runtime_environment_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("runtime_environments.id")
    )
    network_profile: Mapped[str] = mapped_column(String(60), nullable=False, default="offline")
    proxy_profile_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    dependency_lock_uri: Mapped[str | None] = mapped_column(String(2048))
    model_cache_uri: Mapped[str | None] = mapped_column(String(2048))
    command: Mapped[str] = mapped_column(Text, nullable=False)
    parameters_json: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    gpu_count: Mapped[int] = mapped_column(Integer, nullable=False)
    cpu_limit: Mapped[str | None] = mapped_column(String(40))
    memory_limit: Mapped[str | None] = mapped_column(String(40))
    status: Mapped[str] = mapped_column(String(60), nullable=False)
    mlflow_run_id: Mapped[str | None] = mapped_column(String(255))
    log_url: Mapped[str | None] = mapped_column(String(2048))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

