from datetime import UTC, datetime

from app.services.audit_events import build_audit_event


def test_build_audit_event_sets_required_fields():
    event = build_audit_event(
        actor_username="alice@example.com",
        action="dataset.create",
        resource_type="dataset",
        resource_id="dataset-1",
        result="success",
        metadata={"name": "raw-invoices"},
    )

    assert event.actor_username == "alice@example.com"
    assert event.action == "dataset.create"
    assert event.resource_type == "dataset"
    assert event.resource_id == "dataset-1"
    assert event.result == "success"
    assert event.metadata_json == {"name": "raw-invoices"}
    assert isinstance(event.event_time, datetime)
    assert event.event_time.tzinfo == UTC
