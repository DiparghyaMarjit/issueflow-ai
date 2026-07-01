"""Activity log business logic."""

from uuid import UUID

from app.core.exceptions import NotFoundError
from app.repositories.activity_repository import ActivityLogRepository
from app.repositories.project_repository import ProjectRepository
from app.repositories.task_repository import TaskRepository
from app.schemas import ActivityLogResponse, PaginatedResponse
from app.utils.pagination import build_paginated_response


class ActivityService:
    def __init__(
        self,
        activity_repo: ActivityLogRepository,
        project_repo: ProjectRepository,
        task_repo: TaskRepository,
    ) -> None:
        self._activity_repo = activity_repo
        self._project_repo = project_repo
        self._task_repo = task_repo

    async def list_by_project(
        self, project_id: UUID, *, offset: int = 0, limit: int = 50
    ) -> PaginatedResponse[ActivityLogResponse]:
        project = await self._project_repo.get_by_id(project_id)
        if not project:
            raise NotFoundError("Project", str(project_id))

        limit = min(max(limit, 1), 100)
        offset = max(offset, 0)

        logs = await self._activity_repo.list_by_project(project_id, offset=offset, limit=limit)

        return build_paginated_response(
            items=[ActivityLogResponse.model_validate(log) for log in logs],
            total=len(logs),
            offset=offset,
            limit=limit,
        )

    async def list_by_task(
        self, task_id: UUID, *, offset: int = 0, limit: int = 50
    ) -> PaginatedResponse[ActivityLogResponse]:
        task = await self._task_repo.get_by_id(task_id)
        if not task or task.is_deleted:
            raise NotFoundError("Task", str(task_id))

        limit = min(max(limit, 1), 100)
        offset = max(offset, 0)

        logs = await self._activity_repo.list_by_task(task_id, offset=offset, limit=limit)

        return build_paginated_response(
            items=[ActivityLogResponse.model_validate(log) for log in logs],
            total=len(logs),
            offset=offset,
            limit=limit,
        )
