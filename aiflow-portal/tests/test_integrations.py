from app.services.integrations import build_integration_status


def test_build_integration_status_defaults_to_unknown():
    status = build_integration_status("gitea", None)

    assert status == {
        "system": "gitea",
        "status": "unknown",
        "url": None,
    }
