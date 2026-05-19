from datetime import UTC, datetime, timedelta
from dataclasses import dataclass
from typing import Callable
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.upload_session import UploadSession
from app.schemas.upload_session import UploadCompleteRequest, UploadSessionCreate
from app.services.s3_client import head_object_metadata as default_head_object_metadata


class UploadVerificationError(ValueError):
    pass


@dataclass(frozen=True)
class UploadVerificationResult:
    ok: bool
    errors: list[str]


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


def iter_manifest_files(manifest_json: dict):
    files = manifest_json.get("files")
    if not isinstance(files, list):
        raise UploadVerificationError("manifest_json.files must be a list")
    for entry in files:
        if not isinstance(entry, dict):
            raise UploadVerificationError("manifest file entries must be objects")
        if not entry.get("object_key"):
            raise UploadVerificationError("manifest file entry requires object_key")
        yield entry


def validate_manifest_in_prefix(manifest_json: dict, *, target_prefix: str) -> None:
    for entry in iter_manifest_files(manifest_json):
        ensure_object_key_in_prefix(
            object_key=str(entry["object_key"]),
            target_prefix=target_prefix,
        )


def verify_upload_session_objects(
    manifest_json: dict,
    *,
    target_prefix: str,
    head_object_metadata: Callable[[str], dict] = default_head_object_metadata,
) -> UploadVerificationResult:
    try:
        validate_manifest_in_prefix(manifest_json, target_prefix=target_prefix)
    except ValueError as exc:
        raise UploadVerificationError(str(exc)) from exc

    errors: list[str] = []
    for entry in iter_manifest_files(manifest_json):
        object_key = str(entry["object_key"])
        expected_size = entry.get("size")
        try:
            metadata = head_object_metadata(object_key)
        except Exception as exc:
            errors.append(f"{object_key} could not be verified: {exc}")
            continue

        if expected_size is not None and metadata.get("ContentLength") != expected_size:
            errors.append(
                f"{object_key} expected size {expected_size} "
                f"but storage has {metadata.get('ContentLength')}"
            )

    return UploadVerificationResult(ok=not errors, errors=errors)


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


def mark_upload_session_verified(db: Session, session: UploadSession) -> UploadSession:
    session.status = "verified"
    session.updated_at = datetime.now(UTC)
    db.commit()
    db.refresh(session)
    return session


def mark_upload_session_failed(
    db: Session,
    session: UploadSession,
    *,
    errors: list[str],
) -> UploadSession:
    session.status = "failed"
    session.manifest_json = {**(session.manifest_json or {}), "verification_errors": errors}
    session.updated_at = datetime.now(UTC)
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

