"""Attachment data access."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Attachment
from app.repositories.base import BaseRepository


class AttachmentRepository(BaseRepository[Attachment]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Attachment)

    async def list_by_task(self, task_id: UUID) -> list[Attachment]:
        stmt = (
            select(Attachment)
            .where(Attachment.task_id == task_id)
            .order_by(Attachment.created_at.desc())
        )
        result = await self._session.scalars(stmt)
        return list(result.all())

    async def get_by_storage_key(self, storage_key: str) -> Attachment | None:
        stmt = select(Attachment).where(Attachment.storage_key == storage_key)
        return await self._session.scalar(stmt)
