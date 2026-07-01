"""Comment business logic."""

from uuid import UUID

from app.core.enums import ActivityAction, NotificationType
from app.core.exceptions import AuthorizationError, NotFoundError
from app.models import ActivityLog, Comment, Notification
from app.repositories.activity_repository import ActivityLogRepository
from app.repositories.comment_repository import CommentRepository
from app.repositories.notification_repository import NotificationRepository
from app.repositories.project_repository import ProjectRepository
from app.repositories.task_repository import TaskRepository
from app.schemas import CommentResponse, CreateCommentRequest, UpdateCommentRequest


class CommentService:
    def __init__(
        self,
        comment_repo: CommentRepository,
        task_repo: TaskRepository,
        project_repo: ProjectRepository,
        activity_repo: ActivityLogRepository,
        notification_repo: NotificationRepository,
    ) -> None:
        self._comment_repo = comment_repo
        self._task_repo = task_repo
        self._project_repo = project_repo
        self._activity_repo = activity_repo
        self._notification_repo = notification_repo

    async def create(
        self, task_id: UUID, author_id: UUID, data: CreateCommentRequest
    ) -> CommentResponse:
        task = await self._task_repo.get_by_id(task_id)
        if not task or task.is_deleted:
            raise NotFoundError("Task", str(task_id))

        project = await self._project_repo.get_by_id(task.project_id)

        comment = Comment(
            task_id=task_id,
            author_id=author_id,
            body=data.body.strip(),
            parent_id=data.parent_id,
        )
        created = await self._comment_repo.create(comment)

        await self._activity_repo.create(
            ActivityLog(
                organization_id=project.organization_id if project else None,
                project_id=task.project_id,
                task_id=task_id,
                actor_id=author_id,
                action=ActivityAction.COMMENTED.value,
                entity_type="comment",
                entity_id=created.id,
            )
        )

        if task.assignee_id and task.assignee_id != author_id:
            await self._notification_repo.create(
                Notification(
                    user_id=task.assignee_id,
                    notification_type=NotificationType.TASK_COMMENTED.value,
                    title="New comment on your task",
                    body=data.body[:200],
                    metadata_={"task_id": str(task_id), "comment_id": str(created.id)},
                )
            )

        return CommentResponse.model_validate(created)

    async def list_by_task(self, task_id: UUID) -> list[CommentResponse]:
        task = await self._task_repo.get_by_id(task_id)
        if not task or task.is_deleted:
            raise NotFoundError("Task", str(task_id))

        comments = await self._comment_repo.list_by_task(task_id)
        return [CommentResponse.model_validate(c) for c in comments]

    async def update(
        self, comment_id: UUID, author_id: UUID, data: UpdateCommentRequest
    ) -> CommentResponse:
        comment = await self._comment_repo.get_by_id(comment_id)
        if not comment:
            raise NotFoundError("Comment", str(comment_id))
        if comment.author_id != author_id:
            raise AuthorizationError("Only the author can edit this comment")

        comment.body = data.body.strip()
        comment.is_edited = True
        updated = await self._comment_repo.update(comment)
        return CommentResponse.model_validate(updated)

    async def delete(self, comment_id: UUID, author_id: UUID) -> None:
        comment = await self._comment_repo.get_by_id(comment_id)
        if not comment:
            raise NotFoundError("Comment", str(comment_id))
        if comment.author_id != author_id:
            raise AuthorizationError("Only the author can delete this comment")

        await self._comment_repo.delete(comment)
