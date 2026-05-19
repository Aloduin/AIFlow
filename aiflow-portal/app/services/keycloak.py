import httpx


class KeycloakClient:
    def __init__(self, issuer_url: str) -> None:
        self.issuer_url = issuer_url.rstrip("/")

    def openid_configuration_url(self) -> str:
        return f"{self.issuer_url}/.well-known/openid-configuration"

    async def get_jwks_uri(self) -> str:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(self.openid_configuration_url())
            response.raise_for_status()
            return response.json()["jwks_uri"]

    async def get_jwks(self) -> dict:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(await self.get_jwks_uri())
            response.raise_for_status()
            return response.json()
