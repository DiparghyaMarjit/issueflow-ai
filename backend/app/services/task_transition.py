"""Task status transition rules."""

from app.core.enums import TaskStatus
from app.core.exceptions import ValidationError

_VALID_TRANSITIONS: dict[TaskStatus, set[TaskStatus]] = {
    TaskStatus.BACKLOG: {TaskStatus.TODO, TaskStatus.CANCELLED},
    TaskStatus.TODO: {TaskStatus.IN_PROGRESS, TaskStatus.BACKLOG, TaskStatus.CANCELLED},
    TaskStatus.IN_PROGRESS: {
        TaskStatus.IN_REVIEW,
        TaskStatus.TODO,
        TaskStatus.CANCELLED,
    },
    TaskStatus.IN_REVIEW: {
        TaskStatus.DONE,
        TaskStatus.IN_PROGRESS,
        TaskStatus.CANCELLED,
    },
    TaskStatus.DONE: {TaskStatus.IN_REVIEW},
    TaskStatus.CANCELLED: {TaskStatus.BACKLOG},
}


def validate_status_transition(current: TaskStatus, new: TaskStatus) -> None:
    if current == new:
        return
    allowed = _VALID_TRANSITIONS.get(current, set())
    if new not in allowed:
        raise ValidationError(
            f"Cannot transition from '{current.value}' to '{new.value}'"
        )
