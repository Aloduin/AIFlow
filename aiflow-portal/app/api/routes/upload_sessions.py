from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import CurrentUserDep
from app.core.audit import audit_success
from app.core.database import get_db
from app.schemas.upload_session import (
    UploadSessionCreate,
    UploadSessionRead,
    UploadUrlRead,
    UploadUrlRequest,
)
from app.services.s3_client import create_presigned_put_url
from app.services.upload_sessions import create_upload_session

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
    _ = session_id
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
