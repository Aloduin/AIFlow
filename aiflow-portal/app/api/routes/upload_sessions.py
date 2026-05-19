from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import CurrentUserDep
from app.core.audit import audit_success
from app.core.database import get_db
from app.schemas.upload_session import (
    UploadCompleteRequest,
    UploadSessionCreate,
    UploadSessionRead,
    UploadVerifyRequest,
    UploadUrlRead,
    UploadUrlRequest,
)
from app.services.s3_client import create_presigned_put_url
from app.services.upload_sessions import (
    complete_upload_session,
    create_upload_session,
    ensure_object_key_in_prefix,
    get_upload_session,
    mark_upload_session_failed,
    mark_upload_session_verified,
    verify_upload_session_objects,
)

router = APIRouter(prefix="/upload-sessions", tags=["upload-sessions"])


@router.post("", response_model=UploadSessionRead)
def create_upload_session_route(
    payload: UploadSessionCreate,
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
):
    session = create_upload_session(db, payload)
    audit_success(
        db,
        user,
        action="dataset.upload_url.create",
        resource_type="upload_session",
        resource_id=str(session.id),
        metadata={"target_prefix": session.target_prefix, "upload_mode": session.upload_mode},
    )
    return session


@router.post("/{session_id}/presigned-put", response_model=UploadUrlRead)
def create_upload_url_route(
    session_id: UUID,
    payload: UploadUrlRequest,
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
):
    session = get_upload_session(db, session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Upload session not found")
    try:
        ensure_object_key_in_prefix(
            object_key=payload.object_key,
            target_prefix=session.target_prefix,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    url = create_presigned_put_url(payload.object_key, payload.content_type)
    audit_success(
        db,
        user,
        action="dataset.upload_url.create",
        resource_type="s3_object",
        resource_id=payload.object_key,
        metadata={"content_type": payload.content_type},
    )
    return UploadUrlRead(url=url, fields=None, expires_in=3600)


@router.post("/{session_id}/complete", response_model=UploadSessionRead)
def complete_upload_session_route(
    session_id: UUID,
    payload: UploadCompleteRequest,
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
):
    session = get_upload_session(db, session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Upload session not found")

    completed = complete_upload_session(db, session, payload)
    audit_success(
        db,
        user,
        action="dataset.upload.complete",
        resource_type="upload_session",
        resource_id=str(completed.id),
        metadata={
            "file_count": payload.file_count,
            "total_bytes": payload.total_bytes,
        },
    )
    return completed


@router.post("/{session_id}/verify", response_model=UploadSessionRead)
def verify_upload_session_route(
    session_id: UUID,
    payload: UploadVerifyRequest,
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
):
    session = get_upload_session(db, session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Upload session not found")

    manifest_json = payload.manifest_json or session.manifest_json
    try:
        result = verify_upload_session_objects(
            manifest_json,
            target_prefix=session.target_prefix,
        )
    except ValueError as exc:
        failed = mark_upload_session_failed(db, session, errors=[str(exc)])
        audit_success(
            db,
            user,
            action="dataset.upload.fail",
            resource_type="upload_session",
            resource_id=str(failed.id),
            metadata={"errors": [str(exc)]},
        )
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if not result.ok:
        failed = mark_upload_session_failed(db, session, errors=result.errors)
        audit_success(
            db,
            user,
            action="dataset.upload.fail",
            resource_type="upload_session",
            resource_id=str(failed.id),
            metadata={"errors": result.errors},
        )
        raise HTTPException(status_code=400, detail={"errors": result.errors})

    verified = mark_upload_session_verified(db, session)
    audit_success(
        db,
        user,
        action="dataset.upload.verify",
        resource_type="upload_session",
        resource_id=str(verified.id),
        metadata={"file_count": len(manifest_json.get("files", []))},
    )
    return verified
