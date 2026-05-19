from pydantic import BaseModel


class DownloadUrlRequest(BaseModel):
    object_key: str
    target_prefix: str
    expires_in: int = 3600


class DownloadUrlRead(BaseModel):
    url: str
    expires_in: int
