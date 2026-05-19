from typing import Annotated

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.permissions import PermissionDenied
from app.core.security import CurrentUser, get_current_user
from app.services.users import upsert_user_from_current_user

CurrentUserDep = Annotated[CurrentUser, Depends(get_current_user)]


def permission_error_to_http(error: PermissionDenied) -> HTTPException:
    return HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error))


def get_current_db_user(current: CurrentUserDep, db: Annotated[Session, Depends(get_db)]):
    return upsert_user_from_current_user(db, current)
