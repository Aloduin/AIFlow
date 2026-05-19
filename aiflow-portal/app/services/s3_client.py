import boto3

from app.core.config import get_settings


def normalize_s3_key(key: str) -> str:
    return key.replace("\\", "/").lstrip("/")


def build_object_params(object_key: str) -> dict[str, str]:
    settings = get_settings()
    return {"Bucket": settings.s3_bucket, "Key": normalize_s3_key(object_key)}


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
    params = build_object_params(object_key)
    if content_type:
        params["ContentType"] = content_type
    return get_s3_client().generate_presigned_url(
        "put_object",
        Params=params,
        ExpiresIn=expires_in,
    )


def create_presigned_get_url(object_key: str, expires_in: int = 3600) -> str:
    return get_s3_client().generate_presigned_url(
        "get_object",
        Params=build_object_params(object_key),
        ExpiresIn=expires_in,
    )


def head_object_metadata(object_key: str) -> dict:
    return get_s3_client().head_object(**build_object_params(object_key))


def bucket_exists() -> bool:
    settings = get_settings()
    client = get_s3_client()
    buckets = client.list_buckets().get("Buckets", [])
    return any(bucket["Name"] == settings.s3_bucket for bucket in buckets)

