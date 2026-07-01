"""Comment data access."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Comment
from app.repositories.base import BaseRepository


class CommentRepository(BaseRepository[Comment]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Comment)

    async def list_by_task(self, task_id: UUID) -> list[Comment]:
        stmt = (
            select(Comment)
            .where(Comment.task_id == task_id)
            .order_by(Comment.created_at.asc())
        )
        result = await self._session.scalars(stmt)
        return list(result.all())

    async def update(self, comment: Comment) -> Comment:
        await self._session.flush()
        await self._session.refresh(comment)
        return comment
