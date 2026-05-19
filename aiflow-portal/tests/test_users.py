from datetime import UTC

from app.core.security import CurrentUser
from app.services.users import build_user_from_current_user


def test_build_user_from_current_user_maps_identity_fields():
    current = CurrentUser(
        username="alice",
        email="alice@example.com",
        groups=["/platform/admins"],
    )

    user = build_user_from_current_user(current)

    assert user.username == "alice"
    assert user.email == "alice@example.com"
    assert user.created_at.tzinfo == UTC
