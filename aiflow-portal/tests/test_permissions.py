import pytest

from app.core.permissions import PermissionDenied, require_project_role
from app.core.security import CurrentUser


def test_require_project_role_allows_matching_role():
    user = CurrentUser(
        username="alice@example.com",
        email="alice@example.com",
        groups=["/tenants/dept-a/projects/invoice-ocr/researchers"],
    )

    require_project_role(
        user, tenant_slug="dept-a", project_slug="invoice-ocr", roles={"researchers"}
    )


def test_require_project_role_denies_missing_role():
    user = CurrentUser(
        username="bob@example.com",
        email="bob@example.com",
        groups=["/tenants/dept-a/projects/invoice-ocr/annotators"],
    )

    with pytest.raises(PermissionDenied):
        require_project_role(
            user,
            tenant_slug="dept-a",
            project_slug="invoice-ocr",
            roles={"researchers"},
        )
