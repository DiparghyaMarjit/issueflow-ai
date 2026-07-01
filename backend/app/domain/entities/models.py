"""Domain entities — pure business objects without ORM coupling."""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4

from app.domain.value_objects.enums import (
    IssuePriority,
    IssueStatus,
    IssueType,
    ProjectRole,
)


def _utcnow() -> datetime:
    return datetime.now(UTC)


@dataclass
class User:
    email: str
    full_name: str
    hashed_password: str
    id: UUID = field(default_factory=uuid4)
    is_active: bool = True
    created_at: datetime = field(default_factory=_utcnow)
    updated_at: datetime = field(default_factory=_utcnow)


@dataclass
class Workspace:
    name: str
    slug: str
    owner_id: UUID
    id: UUID = field(default_factory=uuid4)
    description: str | None = None
    created_at: datetime = field(default_factory=_utcnow)
    updated_at: datetime = field(default_factory=_utcnow)


@dataclass
class Project:
    workspace_id: UUID
    name: str
    key: str
    id: UUID = field(default_factory=uuid4)
    description: str | None = None
    created_at: datetime = field(default_factory=_utcnow)
    updated_at: datetime = field(default_factory=_utcnow)


@dataclass
class ProjectMember:
    project_id: UUID
    user_id: UUID
    role: ProjectRole
    id: UUID = field(default_factory=uuid4)
    joined_at: datetime = field(default_factory=_utcnow)


@dataclass
class Issue:
    project_id: UUID
    reporter_id: UUID
    title: str
    issue_type: IssueType
    id: UUID = field(default_factory=uuid4)
    description: str | None = None
    status: IssueStatus = IssueStatus.BACKLOG
    priority: IssuePriority = IssuePriority.MEDIUM
    assignee_id: UUID | None = None
    parent_id: UUID | None = None
    story_points: int | None = None
    ai_summary: str | None = None
    created_at: datetime = field(default_factory=_utcnow)
    updated_at: datetime = field(default_factory=_utcnow)

    def transition_to(self, new_status: IssueStatus) -> None:
        allowed = _VALID_TRANSITIONS.get(self.status, set())
        if new_status not in allowed and new_status != self.status:
            raise ValueError(
                f"Cannot transition from {self.status.value} to {new_status.value}"
            )
        self.status = new_status
        self.updated_at = _utcnow()


_VALID_TRANSITIONS: dict[IssueStatus, set[IssueStatus]] = {
    IssueStatus.BACKLOG: {IssueStatus.TODO, IssueStatus.CANCELLED},
    IssueStatus.TODO: {IssueStatus.IN_PROGRESS, IssueStatus.BACKLOG, IssueStatus.CANCELLED},
    IssueStatus.IN_PROGRESS: {
        IssueStatus.IN_REVIEW,
        IssueStatus.TODO,
        IssueStatus.CANCELLED,
    },
    IssueStatus.IN_REVIEW: {
        IssueStatus.DONE,
        IssueStatus.IN_PROGRESS,
        IssueStatus.CANCELLED,
    },
    IssueStatus.DONE: {IssueStatus.IN_REVIEW},
    IssueStatus.CANCELLED: {IssueStatus.BACKLOG},
}
