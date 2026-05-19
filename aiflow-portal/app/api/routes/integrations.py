from fastapi import APIRouter

from app.api.deps import CurrentUserDep
from app.schemas.integration import IntegrationStatus
from app.services.integrations import list_integration_statuses

router = APIRouter(prefix="/integrations", tags=["integrations"])


@router.get("/health", response_model=list[IntegrationStatus])
def integration_health(user: CurrentUserDep):
    _ = user
    return list_integration_statuses()
