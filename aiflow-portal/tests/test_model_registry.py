import pytest

from app.services.model_registry import validate_model_status_transition


def test_validate_model_status_transition_allows_release_path():
    validate_model_status_transition("development", "candidate")
    validate_model_status_transition("candidate", "validated")
    validate_model_status_transition("validated", "production")
    validate_model_status_transition("production", "archived")


def test_validate_model_status_transition_allows_archiving_from_candidate():
    validate_model_status_transition("candidate", "archived")


def test_validate_model_status_transition_rejects_reopen_from_archived():
    with pytest.raises(ValueError):
        validate_model_status_transition("archived", "candidate")


def test_validate_model_status_transition_rejects_skipping_validation():
    with pytest.raises(ValueError):
        validate_model_status_transition("candidate", "production")
