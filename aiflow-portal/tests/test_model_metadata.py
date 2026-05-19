import app.models  # noqa: F401
from app.models.base import Base


def test_expected_tables_are_registered():
    expected = {
        "users",
        "tenants",
        "projects",
        "project_memberships",
        "datasets",
        "dataset_versions",
        "upload_sessions",
        "runtime_environments",
        "training_jobs",
        "registered_models",
        "integration_resources",
        "audit_events",
    }

    assert expected.issubset(set(Base.metadata.tables.keys()))
