from pathlib import Path


def build_manifest(root: Path) -> list[dict[str, int | str]]:
    files: list[dict[str, int | str]] = []
    for path in sorted(root.rglob("*")):
        if path.is_file():
            files.append(
                {
                    "path": str(path.relative_to(root)).replace("\\", "/"),
                    "size": path.stat().st_size,
                }
            )
    return files
