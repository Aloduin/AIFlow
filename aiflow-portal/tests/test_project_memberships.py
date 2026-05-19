import pytest

from app.services.project_memberships import validate_project_role


def test_validate_project_role_accepts_supported_roles():
    for role in ["admins", "researchers", "annotators", "auditors"]:
        validate_project_role(role)


def test_validate_project_role_rejects_unknown_role():
    with pytest.raises(ValueError):
        validate_project_role("owners")
