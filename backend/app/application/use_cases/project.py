"""Project use cases."""

from uuid import UUID

from app.application.dto.schemas import CreateProjectDTO, ProjectResponseDTO
from app.domain.entities.models import Project
from app.domain.exceptions import DuplicateEntityError, EntityNotFoundError
from app.domain.repositories.interfaces import ProjectRepository, WorkspaceRepository


class ProjectUseCase:
    def __init__(
        self,
        project_repo: ProjectRepository,
        workspace_repo: WorkspaceRepository,
    ) -> None:
        self._project_repo = project_repo
        self._workspace_repo = workspace_repo

    async def create(
        self, workspace_id: UUID, dto: CreateProjectDTO
    ) -> ProjectResponseDTO:
        workspace = await self._workspace_repo.get_by_id(workspace_id)
        if not workspace:
            raise EntityNotFoundError("Workspace", str(workspace_id))

        existing = await self._project_repo.get_by_key(workspace_id, dto.key.upper())
        if existing:
            raise DuplicateEntityError("Project", "key")

        project = Project(
            workspace_id=workspace_id,
            name=dto.name.strip(),
            key=dto.key.upper(),
            description=dto.description,
        )
        created = await self._project_repo.create(project)
        return ProjectResponseDTO.model_validate(created)

    async def list_by_workspace(self, workspace_id: UUID) -> list[ProjectResponseDTO]:
        workspace = await self._workspace_repo.get_by_id(workspace_id)
        if not workspace:
            raise EntityNotFoundError("Workspace", str(workspace_id))

        projects = await self._project_repo.list_by_workspace(workspace_id)
        return [ProjectResponseDTO.model_validate(p) for p in projects]
