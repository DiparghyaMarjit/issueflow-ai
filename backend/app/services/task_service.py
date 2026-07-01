"""Task business logic."""

from uuid import UUID

from app.core.enums import ActivityAction, NotificationType, TaskStatus
from app.core.exceptions import NotFoundError
from app.models import ActivityLog, Notification, Task
from app.repositories.activity_repository import ActivityLogRepository
from app.repositories.notification_repository import NotificationRepository
from app.repositories.project_repository import ProjectRepository
from app.repositories.task_repository import TaskRepository
from app.schemas import (
    CreateTaskRequest,
    PaginatedResponse,
    TaskResponse,
    UpdateTaskRequest,
)
from app.services.task_transition import validate_status_transition
from app.utils.pagination import build_paginated_response


class TaskService:
    def __init__(
        self,
        task_repo: TaskRepository,
        project_repo: ProjectRepository,
        activity_repo: ActivityLogRepository,
        notification_repo: NotificationRepository,
    ) -> None:
        self._task_repo = task_repo
        self._project_repo = project_repo
        self._activity_repo = activity_repo
        self._notification_repo = notification_repo

    async def create(
        self, project_id: UUID, reporter_id: UUID, data: CreateTaskRequest
    ) -> TaskResponse:
        project = await self._project_repo.get_by_id(project_id)
        if not project or project.is_archived:
            raise NotFoundError("Project", str(project_id))

        task = Task(
            project_id=project_id,
            reporter_id=reporter_id,
            title=data.title.strip(),
            description=data.description,
            task_type=data.task_type.value,
            priority=data.priority.value,
            assignee_id=data.assignee_id,
            parent_id=data.parent_id,
            story_points=data.story_points,
        )
        created = await self._task_repo.create(task)

        await self._activity_repo.create(
            ActivityLog(
                organization_id=project.organization_id,
                project_id=project_id,
                task_id=created.id,
                actor_id=reporter_id,
                action=ActivityAction.CREATED.value,
                entity_type="task",
                entity_id=created.id,
            )
        )

        if data.assignee_id:
            await self._notify_assignee(data.assignee_id, created)

        return TaskResponse.model_validate(created)

    async def get_by_id(self, task_id: UUID) -> TaskResponse:
        task = await self._task_repo.get_by_id(task_id)
        if not task or task.is_deleted:
            raise NotFoundError("Task", str(task_id))
        return TaskResponse.model_validate(task)

    async def update(self, task_id: UUID, actor_id: UUID, data: UpdateTaskRequest) -> TaskResponse:
        task = await self._task_repo.get_by_id(task_id)
        if not task or task.is_deleted:
            raise NotFoundError("Task", str(task_id))

        project = await self._project_repo.get_by_id(task.project_id)
        changes: dict[str, object] = {}

        if data.title is not None:
            changes["title"] = data.title.strip()
            task.title = data.title.strip()
        if data.description is not None:
            changes["description"] = data.description
            task.description = data.description
        if data.priority is not None:
            changes["priority"] = data.priority.value
            task.priority = data.priority.value
        if data.story_points is not None:
            changes["story_points"] = data.story_points
            task.story_points = data.story_points
        if data.assignee_id is not None:
            changes["assignee_id"] = str(data.assignee_id)
            task.assignee_id = data.assignee_id
            await self._notify_assignee(data.assignee_id, task)
        if data.status is not None:
            validate_status_transition(TaskStatus(task.status), data.status)
            changes["status"] = data.status.value
            task.status = data.status.value

        updated = await self._task_repo.update(task)

        if changes:
            action = (
                ActivityAction.STATUS_CHANGED.value
                if "status" in changes
                else ActivityAction.UPDATED.value
            )
            await self._activity_repo.create(
                ActivityLog(
                    organization_id=project.organization_id if project else None,
                    project_id=task.project_id,
                    task_id=task.id,
                    actor_id=actor_id,
                    action=action,
                    entity_type="task",
                    entity_id=task.id,
                    changes=changes,
                )
            )

        return TaskResponse.model_validate(updated)

    async def delete(self, task_id: UUID, actor_id: UUID) -> None:
        task = await self._task_repo.get_by_id(task_id)
        if not task or task.is_deleted:
            raise NotFoundError("Task", str(task_id))

        project = await self._project_repo.get_by_id(task.project_id)
        task.is_deleted = True
        await self._task_repo.update(task)

        await self._activity_repo.create(
            ActivityLog(
                organization_id=project.organization_id if project else None,
                project_id=task.project_id,
                task_id=task.id,
                actor_id=actor_id,
                action=ActivityAction.DELETED.value,
                entity_type="task",
                entity_id=task.id,
            )
        )

    async def list_by_project(
        self,
        project_id: UUID,
        *,
        status: str | None = None,
        assignee_id: UUID | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> PaginatedResponse[TaskResponse]:
        project = await self._project_repo.get_by_id(project_id)
        if not project or project.is_archived:
            raise NotFoundError("Project", str(project_id))

        limit = min(max(limit, 1), 100)
        offset = max(offset, 0)

        tasks = await self._task_repo.list_by_project(
            project_id,
            status=status,
            assignee_id=assignee_id,
            offset=offset,
            limit=limit,
        )
        total = await self._task_repo.count_by_project(project_id)

        return build_paginated_response(
            items=[TaskResponse.model_validate(t) for t in tasks],
            total=total,
            offset=offset,
            limit=limit,
        )

    async def _notify_assignee(self, assignee_id: UUID, task: Task) -> None:
        await self._notification_repo.create(
            Notification(
                user_id=assignee_id,
                notification_type=NotificationType.TASK_ASSIGNED.value,
                title="Task assigned to you",
                body=f"You were assigned to: {task.title}",
                metadata_={"task_id": str(task.id), "project_id": str(task.project_id)},
            )
        )
