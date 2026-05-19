import pytest

from app.services.upload_sessions import ensure_object_key_in_prefix


def test_ensure_object_key_in_prefix_allows_scoped_key():
    ensure_object_key_in_prefix(
        object_key="tenants/dept-a/projects/p1/raw/data/v1/file.txt",
        target_prefix="tenants/dept-a/projects/p1/raw/data/v1/",
    )


def test_ensure_object_key_in_prefix_rejects_escape():
    with pytest.raises(ValueError):
        ensure_object_key_in_prefix(
            object_key="tenants/dept-a/projects/p2/raw/data/v1/file.txt",
            target_prefix="tenants/dept-a/projects/p1/raw/data/v1/",
        )
