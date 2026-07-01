"""Task status transition tests."""

import pytest

from app.core.enums import TaskStatus
from app.core.exceptions import ValidationError
from app.services.task_transition import validate_status_transition


def test_valid_transition() -> None:
    validate_status_transition(TaskStatus.BACKLOG, TaskStatus.TODO)


def test_invalid_transition() -> None:
    with pytest.raises(ValidationError):
        validate_status_transition(TaskStatus.BACKLOG, TaskStatus.DONE)


def test_same_status_allowed() -> None:
    validate_status_transition(TaskStatus.TODO, TaskStatus.TODO)
