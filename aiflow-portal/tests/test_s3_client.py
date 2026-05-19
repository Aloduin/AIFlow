from app.services import s3_client
from app.services.s3_client import build_object_params, normalize_s3_key


def test_normalize_s3_key_uses_forward_slashes():
    assert normalize_s3_key("a\\b\\c.txt") == "a/b/c.txt"


def test_build_object_params_uses_bucket_and_normalized_key(monkeypatch):
    class Settings:
        s3_bucket = "ai-platform"

    monkeypatch.setattr(s3_client, "get_settings", lambda: Settings())

    assert build_object_params("a\\b.txt") == {"Bucket": "ai-platform", "Key": "a/b.txt"}


def test_create_presigned_get_url_uses_get_object(monkeypatch):
    calls = {}

    class Client:
        def generate_presigned_url(self, operation, Params, ExpiresIn):
            calls["operation"] = operation
            calls["params"] = Params
            calls["expires_in"] = ExpiresIn
            return "https://example.test/download"

    class Settings:
        s3_bucket = "ai-platform"

    monkeypatch.setattr(s3_client, "get_settings", lambda: Settings())
    monkeypatch.setattr(s3_client, "get_s3_client", lambda: Client())

    url = s3_client.create_presigned_get_url("data\\file.csv", expires_in=600)

    assert url == "https://example.test/download"
    assert calls == {
        "operation": "get_object",
        "params": {"Bucket": "ai-platform", "Key": "data/file.csv"},
        "expires_in": 600,
    }
