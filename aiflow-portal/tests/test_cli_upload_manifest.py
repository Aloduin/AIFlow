from pathlib import Path

from app.cli.upload import build_manifest


def test_build_manifest_records_file_size(tmp_path: Path):
    sample = tmp_path / "sample.txt"
    sample.write_text("hello", encoding="utf-8")

    manifest = build_manifest(tmp_path)

    assert manifest == [
        {
            "path": "sample.txt",
            "size": 5,
        }
    ]
