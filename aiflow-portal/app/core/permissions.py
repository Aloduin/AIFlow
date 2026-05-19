from app.core.security import CurrentUser


class PermissionDenied(Exception):
    pass


def is_platform_admin(user: CurrentUser) -> bool:
    return "/platform/admins" in user.groups


def project_group(tenant_slug: str, project_slug: str, role: str) -> str:
    return f"/tenants/{tenant_slug}/projects/{project_slug}/{role}"


def require_platform_admin(user: CurrentUser) -> None:
    if not is_platform_admin(user):
        raise PermissionDenied("platform administrator role is required")


def require_project_role(
    user: CurrentUser,
    *,
    tenant_slug: str,
    project_slug: str,
    roles: set[str],
) -> None:
    if is_platform_admin(user):
        return

    allowed_groups = {project_group(tenant_slug, project_slug, role) for role in roles}
    if allowed_groups.isdisjoint(set(user.groups)):
        raise PermissionDenied("project role is required")

