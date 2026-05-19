def build_integration_status(system: str, url: str | None) -> dict[str, str | None]:
    return {"system": system, "status": "unknown", "url": url}


def list_integration_statuses() -> list[dict[str, str | None]]:
    systems = [
        ("gitea", None),
        ("rustfs", None),
        ("mlflow", None),
        ("label-studio", None),
        ("harbor", None),
        ("jupyterhub", None),
        ("loki", None),
        ("prometheus", None),
    ]
    return [build_integration_status(system, url) for system, url in systems]

