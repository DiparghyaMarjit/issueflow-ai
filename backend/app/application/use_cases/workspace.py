"""Workspace use cases."""

from uuid import UUID

from app.application.dto.schemas import CreateWorkspaceDTO, WorkspaceResponseDTO
from app.domain.entities.models import Workspace
from app.domain.exceptions import DuplicateEntityError, EntityNotFoundError
from app.domain.repositories.interfaces import WorkspaceRepository


class WorkspaceUseCase:
    def __init__(self, workspace_repo: WorkspaceRepository) -> None:
        self._workspace_repo = workspace_repo

    async def create(
        self, owner_id: UUID, dto: CreateWorkspaceDTO
    ) -> WorkspaceResponseDTO:
        existing = await self._workspace_repo.get_by_slug(dto.slug)
        if existing:
            raise DuplicateEntityError("Workspace", "slug")

        workspace = Workspace(
            name=dto.name.strip(),
            slug=dto.slug.lower(),
            owner_id=owner_id,
            description=dto.description,
        )
        created = await self._workspace_repo.create(workspace)
        return WorkspaceResponseDTO.model_validate(created)

    async def get_by_id(self, workspace_id: UUID) -> WorkspaceResponseDTO:
        workspace = await self._workspace_repo.get_by_id(workspace_id)
        if not workspace:
            raise EntityNotFoundError("Workspace", str(workspace_id))
        return WorkspaceResponseDTO.model_validate(workspace)

    async def list_for_user(self, owner_id: UUID) -> list[WorkspaceResponseDTO]:
        workspaces = await self._workspace_repo.list_by_owner(owner_id)
        return [WorkspaceResponseDTO.model_validate(w) for w in workspaces]
