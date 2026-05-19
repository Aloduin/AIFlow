from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class UploadSessionCreate(BaseModel):
    dataset_version_id: UUID
    created_by: UUID
    upload_mode: str
    target_prefix: str
    expected_file_count: int | None = None
    expected_total_bytes: int | None = None


class UploadUrlRequest(BaseModel):
    object_key: str
    content_type: str | None = None


class UploadUrlRead(BaseModel):
    url: str
    fields: dict | None = None
    expires_in: int


class UploadCompleteRequest(BaseModel):
    manifest_json: dict
    file_count: int
    total_bytes: int


class UploadVerifyRequest(BaseModel):
    manifest_json: dict | None = None


class UploadSessionRead(BaseModel):
    id: UUID
    dataset_version_id: UUID
    upload_mode: str
    target_prefix: str
    status: str
    expires_at: datetime
    manifest_json: dict

    model_config = ConfigDict(from_attributes=True)

