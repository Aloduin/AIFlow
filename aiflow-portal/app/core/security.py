from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

bearer_scheme = HTTPBearer(auto_error=False)


class CurrentUser(BaseModel):
    username: str
    email: str | None = None
    groups: list[str] = []


def decode_dev_token(token: str) -> CurrentUser:
    if token == "dev-platform-admin":
        return CurrentUser(
            username="admin@example.com",
            email="admin@example.com",
            groups=["/platform/admins"],
        )
    if token == "dev-researcher":
        return CurrentUser(
            username="researcher@example.com",
            email="researcher@example.com",
            groups=["/tenants/dept-a/projects/invoice-ocr/researchers"],
        )
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid development token")


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> CurrentUser:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing bearer token")
    return decode_dev_token(credentials.credentials)

