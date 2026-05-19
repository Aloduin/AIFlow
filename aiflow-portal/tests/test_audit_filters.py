from uuid import uuid4

import pytest

from app.core.permissions import PermissionDenied
from app.core.security import CurrentUser
from app.services.audit_events import AuditEventFilters, ensure_can_search_audit_events


def test_audit_event_filters_defaults_to_limit_100():
    filters = AuditEventFilters()

    assert filters.limit == 100


def test_audit_event_filters_keep_project_scope():
    project_id = uuid4()
    filters = AuditEventFilters(project_id=project_id, action="dataset.create")

    assert filters.project_id == project_id
    assert filters.action == "dataset.create"


def test_non_admin_audit_search_requires_project_scope():
    user = CurrentUser(username="alice", groups=["/tenants/acme/projects/ml/viewers"])

    with pytest.raises(PermissionDenied):
        ensure_can_search_audit_events(user, AuditEventFilters())


def test_platform_admin_can_search_audit_without_project_scope():
    user = CurrentUser(username="admin", groups=["/platform/admins"])

    ensure_can_search_audit_events(user, AuditEventFilters())
