from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import CurrentUserDep
from app.core.audit import audit_success
from app.core.database import get_db
from app.schemas.download import DownloadUrlRead, DownloadUrlRequest
from app.services.s3_client import create_presigned_get_url
from app.services.upload_sessions import ensure_object_key_in_prefix

router = APIRouter(prefix="/downloads", tags=["downloads"])


@router.post("/presigned-get", response_model=DownloadUrlRead)
def create_download_url_route(
    payload: DownloadUrlRequest,
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
):
    try:
        ensure_object_key_in_prefix(
            object_key=payload.object_key,
            target_prefix=payload.target_prefix,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    url = create_presigned_get_url(payload.object_key, expires_in=payload.expires_in)
    audit_success(
        db,
        user,
        action="dataset.download_url.create",
        resource_type="s3_object",
        resource_id=payload.object_key,
        metadata={
            "target_prefix": payload.target_prefix,
            "expires_in": payload.expires_in,
        },
    )
    return DownloadUrlRead(url=url, expires_in=payload.expires_in)
