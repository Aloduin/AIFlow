from typing import Annotated

from fastapi import Depends, HTTPException, status

from app.core.permissions import PermissionDenied
from app.core.security import CurrentUser, get_current_user

CurrentUserDep = Annotated[CurrentUser, Depends(get_current_user)]


def permission_error_to_http(error: PermissionDenied) -> HTTPException:
    return HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error))
