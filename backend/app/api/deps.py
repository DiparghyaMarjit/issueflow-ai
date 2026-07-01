"""FastAPI dependency injection."""

from typing import Annotated
from uuid import UUID

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.rbac import CurrentUser
from app.database.session import get_db
from app.llm.factory import get_llm_provider
from app.repositories import (
    ActivityLogRepository,
    AttachmentRepository,
    CommentRepository,
    NotificationRepository,
    OrganizationRepository,
    ProjectRepository,
    TaskRepository,
    UserRepository,
)
from app.repositories.auth_token_repository import AuthTokenRepository
from app.repositories.refresh_token_repository import RefreshTokenRepository
from app.services import (
    ActivityService,
    AttachmentService,
    AuthService,
    CommentService,
    NotificationService,
    OrganizationService,
    ProjectService,
    TaskService,
    UserService,
)
from app.services.ai_service import AIService
from app.services.email_service import EmailService, build_email_service

DbSession = Annotated[AsyncSession, Depends(get_db)]


def get_user_repo(session: DbSession) -> UserRepository:
    return UserRepository(session)


def get_org_repo(session: DbSession) -> OrganizationRepository:
    return OrganizationRepository(session)


def get_project_repo(session: DbSession) -> ProjectRepository:
    return ProjectRepository(session)


def get_task_repo(session: DbSession) -> TaskRepository:
    return TaskRepository(session)


def get_comment_repo(session: DbSession) -> CommentRepository:
    return CommentRepository(session)


def get_attachment_repo(session: DbSession) -> AttachmentRepository:
    return AttachmentRepository(session)


def get_notification_repo(session: DbSession) -> NotificationRepository:
    return NotificationRepository(session)


def get_activity_repo(session: DbSession) -> ActivityLogRepository:
    return ActivityLogRepository(session)


def get_refresh_token_repo(session: DbSession) -> RefreshTokenRepository:
    return RefreshTokenRepository(session)


def get_auth_token_repo(session: DbSession) -> AuthTokenRepository:
    return AuthTokenRepository(session)


def get_email_service() -> EmailService:
    return build_email_service()


def get_auth_service(
    user_repo: Annotated[UserRepository, Depends(get_user_repo)],
    refresh_repo: Annotated[RefreshTokenRepository, Depends(get_refresh_token_repo)],
    auth_token_repo: Annotated[AuthTokenRepository, Depends(get_auth_token_repo)],
    email_service: Annotated[EmailService, Depends(get_email_service)],
) -> AuthService:
    return AuthService(user_repo, refresh_repo, auth_token_repo, email_service)


def get_user_service(user_repo: Annotated[UserRepository, Depends(get_user_repo)]) -> UserService:
    return UserService(user_repo)


def get_organization_service(
    org_repo: Annotated[OrganizationRepository, Depends(get_org_repo)],
    activity_repo: Annotated[ActivityLogRepository, Depends(get_activity_repo)],
) -> OrganizationService:
    return OrganizationService(org_repo, activity_repo)


def get_project_service(
    project_repo: Annotated[ProjectRepository, Depends(get_project_repo)],
    org_repo: Annotated[OrganizationRepository, Depends(get_org_repo)],
    activity_repo: Annotated[ActivityLogRepository, Depends(get_activity_repo)],
) -> ProjectService:
    return ProjectService(project_repo, org_repo, activity_repo)


def get_task_service(
    task_repo: Annotated[TaskRepository, Depends(get_task_repo)],
    project_repo: Annotated[ProjectRepository, Depends(get_project_repo)],
    activity_repo: Annotated[ActivityLogRepository, Depends(get_activity_repo)],
    notification_repo: Annotated[NotificationRepository, Depends(get_notification_repo)],
) -> TaskService:
    return TaskService(task_repo, project_repo, activity_repo, notification_repo)


def get_comment_service(
    comment_repo: Annotated[CommentRepository, Depends(get_comment_repo)],
    task_repo: Annotated[TaskRepository, Depends(get_task_repo)],
    project_repo: Annotated[ProjectRepository, Depends(get_project_repo)],
    activity_repo: Annotated[ActivityLogRepository, Depends(get_activity_repo)],
    notification_repo: Annotated[NotificationRepository, Depends(get_notification_repo)],
) -> CommentService:
    return CommentService(
        comment_repo, task_repo, project_repo, activity_repo, notification_repo
    )


def get_attachment_service(
    attachment_repo: Annotated[AttachmentRepository, Depends(get_attachment_repo)],
    task_repo: Annotated[TaskRepository, Depends(get_task_repo)],
    project_repo: Annotated[ProjectRepository, Depends(get_project_repo)],
    activity_repo: Annotated[ActivityLogRepository, Depends(get_activity_repo)],
) -> AttachmentService:
    return AttachmentService(attachment_repo, task_repo, project_repo, activity_repo)


def get_notification_service(
    notification_repo: Annotated[NotificationRepository, Depends(get_notification_repo)],
) -> NotificationService:
    return NotificationService(notification_repo)


def get_activity_service(
    activity_repo: Annotated[ActivityLogRepository, Depends(get_activity_repo)],
    project_repo: Annotated[ProjectRepository, Depends(get_project_repo)],
    task_repo: Annotated[TaskRepository, Depends(get_task_repo)],
) -> ActivityService:
    return ActivityService(activity_repo, project_repo, task_repo)


def get_ai_service() -> AIService:
    return AIService(get_llm_provider())


async def get_current_user_id(current_user: CurrentUser) -> UUID:
    return current_user.id


CurrentUserId = Annotated[UUID, Depends(get_current_user_id)]

AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
UserServiceDep = Annotated[UserService, Depends(get_user_service)]
OrganizationServiceDep = Annotated[OrganizationService, Depends(get_organization_service)]
ProjectServiceDep = Annotated[ProjectService, Depends(get_project_service)]
TaskServiceDep = Annotated[TaskService, Depends(get_task_service)]
CommentServiceDep = Annotated[CommentService, Depends(get_comment_service)]
AttachmentServiceDep = Annotated[AttachmentService, Depends(get_attachment_service)]
NotificationServiceDep = Annotated[NotificationService, Depends(get_notification_service)]
ActivityServiceDep = Annotated[ActivityService, Depends(get_activity_service)]
AIServiceDep = Annotated[AIService, Depends(get_ai_service)]
