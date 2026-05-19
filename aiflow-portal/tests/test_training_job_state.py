import pytest

from app.services.training_jobs import validate_status_transition


def test_validate_status_transition_allows_normal_lifecycle():
    validate_status_transition("queued", "running")
    validate_status_transition("running", "succeeded")


def test_validate_status_transition_allows_cancel_before_terminal_state():
    validate_status_transition("queued", "canceled")
    validate_status_transition("running", "canceled")


def test_validate_status_transition_rejects_skipping_running():
    with pytest.raises(ValueError):
        validate_status_transition("queued", "succeeded")


def test_validate_status_transition_rejects_terminal_reopen():
    with pytest.raises(ValueError):
        validate_status_transition("failed", "running")
