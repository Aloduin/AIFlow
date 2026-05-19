import pytest

from app.services.upload_sessions import (
    UploadVerificationError,
    iter_manifest_files,
    validate_manifest_in_prefix,
    verify_upload_session_objects,
)


def test_iter_manifest_files_reads_files_array():
    manifest = {"files": [{"object_key": "a/b.txt", "size": 12}]}

    assert list(iter_manifest_files(manifest)) == [{"object_key": "a/b.txt", "size": 12}]


def test_validate_manifest_in_prefix_rejects_escape():
    manifest = {"files": [{"object_key": "tenants/dept/projects/p2/raw/file.txt", "size": 12}]}

    with pytest.raises(ValueError):
        validate_manifest_in_prefix(
            manifest,
            target_prefix="tenants/dept/projects/p1/raw/",
        )


def test_verify_upload_session_objects_reports_size_mismatch():
    manifest = {"files": [{"object_key": "tenants/dept/projects/p1/raw/file.txt", "size": 12}]}

    def head_object_metadata(object_key):
        return {"ContentLength": 10}

    result = verify_upload_session_objects(
        manifest,
        target_prefix="tenants/dept/projects/p1/raw/",
        head_object_metadata=head_object_metadata,
    )

    assert result.ok is False
    assert result.errors == [
        "tenants/dept/projects/p1/raw/file.txt expected size 12 but storage has 10"
    ]


def test_verify_upload_session_objects_raises_for_unscoped_key():
    manifest = {"files": [{"object_key": "tenants/dept/projects/p2/raw/file.txt", "size": 12}]}

    with pytest.raises(UploadVerificationError):
        verify_upload_session_objects(
            manifest,
            target_prefix="tenants/dept/projects/p1/raw/",
            head_object_metadata=lambda object_key: {"ContentLength": 12},
        )
