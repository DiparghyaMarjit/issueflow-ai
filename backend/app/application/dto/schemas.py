"""Data transfer objects for application boundaries."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.domain.value_objects.enums import IssuePriority, IssueStatus, IssueType


class BaseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# --- Auth ---


class RegisterUserDTO(BaseDTO):
    email: EmailStr
    full_name: str = Field(min_length=1, max_length=200)
    password: str = Field(min_length=8, max_length=128)


class LoginDTO(BaseDTO):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class TokenDTO(BaseDTO):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserResponseDTO(BaseDTO):
    id: UUID
    email: EmailStr
    full_name: str
    is_active: bool
    created_at: datetime


# --- Workspace ---


class CreateWorkspaceDTO(BaseDTO):
    name: str = Field(min_length=1, max_length=200)
    slug: str = Field(min_length=2, max_length=50, pattern=r"^[a-z0-9-]+$")
    description: str | None = Field(default=None, max_length=2000)


class WorkspaceResponseDTO(BaseDTO):
    id: UUID
    name: str
    slug: str
    owner_id: UUID
    description: str | None
    created_at: datetime


# --- Project ---


class CreateProjectDTO(BaseDTO):
    name: str = Field(min_length=1, max_length=200)
    key: str = Field(min_length=2, max_length=10, pattern=r"^[A-Z][A-Z0-9]*$")
    description: str | None = Field(default=None, max_length=2000)


class ProjectResponseDTO(BaseDTO):
    id: UUID
    workspace_id: UUID
    name: str
    key: str
    description: str | None
    created_at: datetime


# --- Issue ---


class CreateIssueDTO(BaseDTO):
    title: str = Field(min_length=1, max_length=500)
    description: str | None = Field(default=None, max_length=10000)
    issue_type: IssueType = IssueType.TASK
    priority: IssuePriority = IssuePriority.MEDIUM
    assignee_id: UUID | None = None
    parent_id: UUID | None = None
    story_points: int | None = Field(default=None, ge=0, le=100)


class UpdateIssueDTO(BaseDTO):
    title: str | None = Field(default=None, min_length=1, max_length=500)
    description: str | None = Field(default=None, max_length=10000)
    status: IssueStatus | None = None
    priority: IssuePriority | None = None
    assignee_id: UUID | None = None
    story_points: int | None = Field(default=None, ge=0, le=100)


class IssueResponseDTO(BaseDTO):
    id: UUID
    project_id: UUID
    reporter_id: UUID
    title: str
    description: str | None
    issue_type: IssueType
    status: IssueStatus
    priority: IssuePriority
    assignee_id: UUID | None
    parent_id: UUID | None
    story_points: int | None
    ai_summary: str | None
    created_at: datetime
    updated_at: datetime


class PaginatedIssuesDTO(BaseDTO):
    items: list[IssueResponseDTO]
    total: int
    offset: int
    limit: int
