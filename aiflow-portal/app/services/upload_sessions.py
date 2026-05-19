from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.upload_session import UploadSession
from app.schemas.upload_session import UploadCompleteRequest, UploadSessionCreate


def build_upload_target_prefix(
    *,
    project_s3_prefix: str,
    dataset_name: str,
    version: str,
    data_class: str,
) -> str:
    return f"{project_s3_prefix}{data_class}/{dataset_name}/{version}/"


def ensure_object_key_in_prefix(*, object_key: str, target_prefix: str) -> None:
    normalized_key = object_key.replace("\\", "/")
    normalized_prefix = target_prefix.replace("\\", "/")
    if ".." in normalized_key.split("/"):
        raise ValueError("object key must not contain parent directory segments")
    if not normalized_key.startswith(normalized_prefix):
        raise ValueError("object key is outside upload session prefix")


def create_upload_session(db: Session, payload: UploadSessionCreate) -> UploadSession:
    now = datetime.now(UTC)
    session = UploadSession(
        dataset_version_id=payload.dataset_version_id,
        created_by=payload.created_by,
        upload_mode=payload.upload_mode,
        target_prefix=payload.target_prefix,
        status="open",
        expires_at=now + timedelta(hours=24),
        expected_file_count=payload.expected_file_count,
        expected_total_bytes=payload.expected_total_bytes,
        manifest_json={},
        created_at=now,
        updated_at=now,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def get_upload_session(db: Session, session_id: UUID) -> UploadSession | None:
    return db.scalar(select(UploadSession).where(UploadSession.id == session_id))


def complete_upload_session(
    db: Session, session: UploadSession, payload: UploadCompleteRequest
) -> UploadSession:
    session.status = "uploaded"
    session.manifest_json = payload.manifest_json
    session.expected_file_count = payload.file_count
    session.expected_total_bytes = payload.total_bytes
    session.updated_at = datetime.now(UTC)
    db.commit()
    db.refresh(session)
    return session

