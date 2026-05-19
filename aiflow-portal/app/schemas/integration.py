from pydantic import BaseModel


class IntegrationStatus(BaseModel):
    system: str
    status: str
    url: str | None

