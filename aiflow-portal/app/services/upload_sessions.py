from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.models.upload_session import UploadSession
from app.schemas.upload_session import UploadSessionCreate


def build_upload_target_prefix(
    *,
    project_s3_prefix: str,
    dataset_name: str,
    version: str,
    data_class: str,
) -> str:
    return f"{project_s3_prefix}{data_class}/{dataset_name}/{version}/"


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

