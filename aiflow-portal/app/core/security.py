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


def validate_claims(claims: dict[str, Any], *, issuer: str, audience: str) -> dict[str, Any]:
    if claims.get("iss") != issuer:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token issuer")

    token_audience = claims.get("aud")
    if isinstance(token_audience, list):
        valid_audience = audience in token_audience
    else:
        valid_audience = token_audience == audience

    if not valid_audience:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token audience")

    return claims


def decode_and_validate_token(
    token: str,
    *,
    key: str | dict,
    algorithms: list[str],
    issuer: str,
    audience: str,
) -> CurrentUser:
    claims = jwt.decode(token, key, algorithms=algorithms, audience=audience, issuer=issuer)
    return user_from_claims(claims)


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

    if settings.app_env != "test":
        validate_claims(
            claims,
            issuer=settings.keycloak_issuer_url,
            audience=settings.keycloak_audience,
        )

    return user_from_claims(claims)
