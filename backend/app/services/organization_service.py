"""Organization business logic."""

from uuid import UUID

from app.core.enums import ActivityAction, OrganizationRole
from app.core.exceptions import ConflictError, NotFoundError
from app.models import ActivityLog, Organization, OrganizationMember
from app.repositories.activity_repository import ActivityLogRepository
from app.repositories.organization_repository import OrganizationRepository
from app.schemas import (
    CreateOrganizationRequest,
    OrganizationResponse,
    UpdateOrganizationRequest,
)


class OrganizationService:
    def __init__(
        self,
        org_repo: OrganizationRepository,
        activity_repo: ActivityLogRepository,
    ) -> None:
        self._org_repo = org_repo
        self._activity_repo = activity_repo

    async def create(
        self, owner_id: UUID, data: CreateOrganizationRequest
    ) -> OrganizationResponse:
        existing = await self._org_repo.get_by_slug(data.slug.lower())
        if existing:
            raise ConflictError("Organization with this slug already exists")

        org = Organization(
            name=data.name.strip(),
            slug=data.slug.lower(),
            owner_id=owner_id,
            description=data.description,
        )
        created = await self._org_repo.create(org)

        await self._org_repo.add_member(
            OrganizationMember(
                organization_id=created.id,
                user_id=owner_id,
                role=OrganizationRole.OWNER.value,
            )
        )

        await self._activity_repo.create(
            ActivityLog(
                organization_id=created.id,
                actor_id=owner_id,
                action=ActivityAction.CREATED.value,
                entity_type="organization",
                entity_id=created.id,
            )
        )

        return OrganizationResponse.model_validate(created)

    async def get_by_id(self, organization_id: UUID) -> OrganizationResponse:
        org = await self._org_repo.get_by_id(organization_id)
        if not org:
            raise NotFoundError("Organization", str(organization_id))
        return OrganizationResponse.model_validate(org)

    async def list_for_user(self, user_id: UUID) -> list[OrganizationResponse]:
        orgs = await self._org_repo.list_for_user(user_id)
        return [OrganizationResponse.model_validate(o) for o in orgs]

    async def update(
        self, organization_id: UUID, actor_id: UUID, data: UpdateOrganizationRequest
    ) -> OrganizationResponse:
        org = await self._org_repo.get_by_id(organization_id)
        if not org:
            raise NotFoundError("Organization", str(organization_id))

        changes: dict[str, object] = {}
        if data.name is not None:
            changes["name"] = data.name.strip()
            org.name = data.name.strip()
        if data.description is not None:
            changes["description"] = data.description
            org.description = data.description

        updated = await self._org_repo.update(org)
        if changes:
            await self._activity_repo.create(
                ActivityLog(
                    organization_id=updated.id,
                    actor_id=actor_id,
                    action=ActivityAction.UPDATED.value,
                    entity_type="organization",
                    entity_id=updated.id,
                    changes=changes,
                )
            )

        return OrganizationResponse.model_validate(updated)
