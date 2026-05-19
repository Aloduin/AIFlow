from app.api.router import api_router


def test_project_memberships_router_is_registered():
    paths = {route.path for route in api_router.routes}

    assert "/api/project-memberships" in paths
