import pytest

from app.services.training_jobs import validate_network_profile


def test_validate_network_profile_accepts_supported_profiles():
    for profile in ["offline", "mirror-only", "proxy-approved", "admin-debug"]:
        validate_network_profile(profile)


def test_validate_network_profile_rejects_unknown_profile():
    with pytest.raises(ValueError):
        validate_network_profile("free-internet")
