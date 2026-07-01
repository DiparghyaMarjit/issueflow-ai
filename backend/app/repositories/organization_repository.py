"""Organization data access."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Organization, OrganizationMember
from app.repositories.base import BaseRepository


class OrganizationRepository(BaseRepository[Organization]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Organization)

    async def get_by_slug(self, slug: str) -> Organization | None:
        stmt = select(Organization).where(Organization.slug == slug)
        return await self._session.scalar(stmt)

    async def list_for_user(self, user_id: UUID) -> list[Organization]:
        stmt = (
            select(Organization)
            .join(OrganizationMember)
            .where(OrganizationMember.user_id == user_id)
            .order_by(Organization.created_at.desc())
        )
        result = await self._session.scalars(stmt)
        return list(result.all())

    async def add_member(self, member: OrganizationMember) -> OrganizationMember:
        self._session.add(member)
        await self._session.flush()
        await self._session.refresh(member)
        return member

    async def get_membership(
        self, organization_id: UUID, user_id: UUID
    ) -> OrganizationMember | None:
        stmt = select(OrganizationMember).where(
            OrganizationMember.organization_id == organization_id,
            OrganizationMember.user_id == user_id,
        )
        return await self._session.scalar(stmt)

    async def update(self, organization: Organization) -> Organization:
        await self._session.flush()
        await self._session.refresh(organization)
        return organization
