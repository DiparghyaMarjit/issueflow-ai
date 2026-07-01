"""Task data access."""

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Task
from app.repositories.base import BaseRepository


class TaskRepository(BaseRepository[Task]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Task)

    async def list_by_project(
        self,
        project_id: UUID,
        *,
        status: str | None = None,
        assignee_id: UUID | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> list[Task]:
        stmt = select(Task).where(
            Task.project_id == project_id,
            Task.is_deleted.is_(False),
        )
        if status:
            stmt = stmt.where(Task.status == status)
        if assignee_id:
            stmt = stmt.where(Task.assignee_id == assignee_id)

        stmt = stmt.order_by(Task.created_at.desc()).offset(offset).limit(limit)
        result = await self._session.scalars(stmt)
        return list(result.all())

    async def count_by_project(self, project_id: UUID) -> int:
        stmt = (
            select(func.count())
            .select_from(Task)
            .where(Task.project_id == project_id, Task.is_deleted.is_(False))
        )
        return await self._session.scalar(stmt) or 0

    async def update(self, task: Task) -> Task:
        await self._session.flush()
        await self._session.refresh(task)
        return task
