"""Project data access."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Project
from app.repositories.base import BaseRepository


class ProjectRepository(BaseRepository[Project]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Project)

    async def get_by_key(self, organization_id: UUID, key: str) -> Project | None:
        stmt = select(Project).where(
            Project.organization_id == organization_id,
            Project.key == key,
        )
        return await self._session.scalar(stmt)

    async def list_by_organization(self, organization_id: UUID) -> list[Project]:
        stmt = (
            select(Project)
            .where(
                Project.organization_id == organization_id,
                Project.is_archived.is_(False),
            )
            .order_by(Project.created_at.desc())
        )
        result = await self._session.scalars(stmt)
        return list(result.all())

    async def update(self, project: Project) -> Project:
        await self._session.flush()
        await self._session.refresh(project)
        return project
