from typing import Annotated, Any

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from pydantic import BaseModel

from app.core.config import get_settings

bearer_scheme = HTTPBearer(auto_error=False)


class CurrentUser(BaseModel):
    username: str
    email: str | None = None
    groups: list[str] = []


def user_from_claims(claims: dict[str, Any]) -> CurrentUser:
    username = claims.get("preferred_username") or claims.get("sub")
    if not username:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has no username")

    groups = claims.get("groups") or []
    if not isinstance(groups, list):
        groups = []

    return CurrentUser(
        username=username,
        email=claims.get("email"),
        groups=[str(group) for group in groups],
    )


def decode_unverified_for_mvp(token: str) -> dict[str, Any]:
    return jwt.get_unverified_claims(token)


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> CurrentUser:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing bearer token")

    settings = get_settings()
    try:
        claims = decode_unverified_for_mvp(credentials.credentials)
    except JWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc

    audience = claims.get("aud")
    if settings.app_env != "test" and audience != settings.keycloak_audience:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token audience")

    return user_from_claims(claims)
