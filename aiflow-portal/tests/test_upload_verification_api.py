from app.api.router import api_router


def test_upload_verification_route_is_registered():
    paths = {route.path for route in api_router.routes}

    assert "/api/upload-sessions/{session_id}/verify" in paths
