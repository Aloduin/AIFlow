from app.api.router import api_router


def test_download_presigned_get_route_is_registered():
    paths = {route.path for route in api_router.routes}

    assert "/api/downloads/presigned-get" in paths
