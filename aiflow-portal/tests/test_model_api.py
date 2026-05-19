from app.api.router import api_router


def test_models_router_is_registered():
    paths = {route.path for route in api_router.routes}

    assert "/api/models" in paths
