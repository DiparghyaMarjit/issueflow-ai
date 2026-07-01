"""Project business logic."""

from uuid import UUID

from app.core.enums import ActivityAction
from app.core.exceptions import ConflictError, NotFoundError
from app.models import ActivityLog, Project
from app.repositories.activity_repository import ActivityLogRepository
from app.repositories.organization_repository import OrganizationRepository
from app.repositories.project_repository import ProjectRepository
from app.schemas import CreateProjectRequest, ProjectResponse, UpdateProjectRequest


class ProjectService:
    def __init__(
        self,
        project_repo: ProjectRepository,
        org_repo: OrganizationRepository,
        activity_repo: ActivityLogRepository,
    ) -> None:
        self._project_repo = project_repo
        self._org_repo = org_repo
        self._activity_repo = activity_repo

    async def create(
        self, organization_id: UUID, actor_id: UUID, data: CreateProjectRequest
    ) -> ProjectResponse:
        org = await self._org_repo.get_by_id(organization_id)
        if not org:
            raise NotFoundError("Organization", str(organization_id))

        existing = await self._project_repo.get_by_key(organization_id, data.key.upper())
        if existing:
            raise ConflictError("Project with this key already exists in organization")

        project = Project(
            organization_id=organization_id,
            name=data.name.strip(),
            key=data.key.upper(),
            description=data.description,
        )
        created = await self._project_repo.create(project)

        await self._activity_repo.create(
            ActivityLog(
                organization_id=organization_id,
                project_id=created.id,
                actor_id=actor_id,
                action=ActivityAction.CREATED.value,
                entity_type="project",
                entity_id=created.id,
            )
        )

        return ProjectResponse.model_validate(created)

    async def get_by_id(self, project_id: UUID) -> ProjectResponse:
        project = await self._project_repo.get_by_id(project_id)
        if not project or project.is_archived:
            raise NotFoundError("Project", str(project_id))
        return ProjectResponse.model_validate(project)

    async def list_by_organization(self, organization_id: UUID) -> list[ProjectResponse]:
        org = await self._org_repo.get_by_id(organization_id)
        if not org:
            raise NotFoundError("Organization", str(organization_id))

        projects = await self._project_repo.list_by_organization(organization_id)
        return [ProjectResponse.model_validate(p) for p in projects]

    async def update(
        self, project_id: UUID, actor_id: UUID, data: UpdateProjectRequest
    ) -> ProjectResponse:
        project = await self._project_repo.get_by_id(project_id)
        if not project or project.is_archived:
            raise NotFoundError("Project", str(project_id))

        changes: dict[str, object] = {}
        if data.name is not None:
            changes["name"] = data.name.strip()
            project.name = data.name.strip()
        if data.description is not None:
            changes["description"] = data.description
            project.description = data.description

        updated = await self._project_repo.update(project)

        if changes:
            await self._activity_repo.create(
                ActivityLog(
                    organization_id=project.organization_id,
                    project_id=project.id,
                    actor_id=actor_id,
                    action=ActivityAction.UPDATED.value,
                    entity_type="project",
                    entity_id=project.id,
                    changes=changes,
                )
            )

        return ProjectResponse.model_validate(updated)
