"""Pydantic request/response schemas."""

from datetime import datetime
from typing import Generic, TypeVar
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.core.enums import (
    NotificationType,
    TaskPriority,
    TaskStatus,
    TaskType,
    UserRole,
)

T = TypeVar("T")


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    offset: int
    limit: int


class MessageResponse(BaseModel):
    message: str


# Auth

class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=1, max_length=200)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class LogoutRequest(BaseModel):
    refresh_token: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str = Field(min_length=1)
    new_password: str = Field(min_length=8, max_length=128)


class VerifyEmailRequest(BaseModel):
    token: str = Field(min_length=1)


class ResendVerificationRequest(BaseModel):
    email: EmailStr


class RegisterResponse(BaseModel):
    user: "UserResponse"
    message: str


# User

class UserResponse(ORMModel):
    id: UUID
    email: EmailStr
    full_name: str
    avatar_url: str | None
    role: UserRole
    is_email_verified: bool
    is_active: bool
    created_at: datetime


class UpdateUserRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=200)
    avatar_url: str | None = Field(default=None, max_length=500)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


# Organization

class CreateOrganizationRequest(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    slug: str = Field(min_length=2, max_length=50, pattern=r"^[a-z0-9-]+$")
    description: str | None = Field(default=None, max_length=2000)


class UpdateOrganizationRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)


class OrganizationResponse(ORMModel):
    id: UUID
    name: str
    slug: str
    owner_id: UUID
    description: str | None
    created_at: datetime


# Project

class CreateProjectRequest(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    key: str = Field(min_length=2, max_length=10, pattern=r"^[A-Z][A-Z0-9]*$")
    description: str | None = Field(default=None, max_length=2000)


class UpdateProjectRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)


class ProjectResponse(ORMModel):
    id: UUID
    organization_id: UUID
    name: str
    key: str
    description: str | None
    is_archived: bool
    created_at: datetime


# Task

class CreateTaskRequest(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    description: str | None = Field(default=None, max_length=10000)
    task_type: TaskType = TaskType.TASK
    priority: TaskPriority = TaskPriority.MEDIUM
    assignee_id: UUID | None = None
    parent_id: UUID | None = None
    story_points: int | None = Field(default=None, ge=0, le=100)


class UpdateTaskRequest(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=500)
    description: str | None = Field(default=None, max_length=10000)
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    assignee_id: UUID | None = None
    story_points: int | None = Field(default=None, ge=0, le=100)


class TaskResponse(ORMModel):
    id: UUID
    project_id: UUID
    reporter_id: UUID
    assignee_id: UUID | None
    parent_id: UUID | None
    title: str
    description: str | None
    task_type: TaskType
    status: TaskStatus
    priority: TaskPriority
    story_points: int | None
    ai_summary: str | None
    created_at: datetime
    updated_at: datetime


# Comment

class CreateCommentRequest(BaseModel):
    body: str = Field(min_length=1, max_length=10000)
    parent_id: UUID | None = None


class UpdateCommentRequest(BaseModel):
    body: str = Field(min_length=1, max_length=10000)


class CommentResponse(ORMModel):
    id: UUID
    task_id: UUID
    author_id: UUID
    parent_id: UUID | None
    body: str
    is_edited: bool
    created_at: datetime
    updated_at: datetime


# Attachment

class CreateAttachmentRequest(BaseModel):
    file_name: str = Field(min_length=1, max_length=255)
    content_type: str = Field(min_length=1, max_length=100)
    file_size: int = Field(gt=0, le=52_428_800)  # 50 MB max
    storage_key: str = Field(min_length=1, max_length=500)


class AttachmentResponse(ORMModel):
    id: UUID
    task_id: UUID
    uploaded_by: UUID
    file_name: str
    content_type: str
    file_size: int
    storage_key: str
    created_at: datetime


# Notification

class NotificationResponse(ORMModel):
    id: UUID
    user_id: UUID
    notification_type: NotificationType
    title: str
    body: str
    is_read: bool
    read_at: datetime | None
    created_at: datetime


class UnreadCountResponse(BaseModel):
    count: int


# Activity

class ActivityLogResponse(ORMModel):
    id: UUID
    organization_id: UUID | None
    project_id: UUID | None
    task_id: UUID | None
    actor_id: UUID
    action: str
    entity_type: str
    entity_id: UUID
    changes: dict | None
    created_at: datetime
