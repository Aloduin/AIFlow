from app.services.s3_client import normalize_s3_key


def test_normalize_s3_key_uses_forward_slashes():
    assert normalize_s3_key("a\\b\\c.txt") == "a/b/c.txt"
