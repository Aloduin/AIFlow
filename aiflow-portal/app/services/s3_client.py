import boto3

from app.core.config import get_settings


def normalize_s3_key(key: str) -> str:
    return key.replace("\\", "/").lstrip("/")


def get_s3_client():
    settings = get_settings()
    return boto3.client(
        "s3",
        endpoint_url=settings.s3_endpoint_url,
        region_name=settings.s3_region,
        aws_access_key_id=settings.s3_access_key_id,
        aws_secret_access_key=settings.s3_secret_access_key,
    )


def create_presigned_put_url(
    object_key: str, content_type: str | None = None, expires_in: int = 3600
) -> str:
    settings = get_settings()
    params = {"Bucket": settings.s3_bucket, "Key": object_key}
    if content_type:
        params["ContentType"] = content_type
    return get_s3_client().generate_presigned_url(
        "put_object",
        Params=params,
        ExpiresIn=expires_in,
    )


def bucket_exists() -> bool:
    settings = get_settings()
    client = get_s3_client()
    buckets = client.list_buckets().get("Buckets", [])
    return any(bucket["Name"] == settings.s3_bucket for bucket in buckets)

