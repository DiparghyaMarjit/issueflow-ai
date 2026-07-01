"""Issue use cases — core PM workflows with optional AI enrichment."""

from uuid import UUID

from app.application.dto.schemas import (
    CreateIssueDTO,
    IssueResponseDTO,
    PaginatedIssuesDTO,
    UpdateIssueDTO,
)
from app.application.interfaces.ai_service import AIService
from app.domain.entities.models import Issue
from app.domain.exceptions import EntityNotFoundError
from app.domain.repositories.interfaces import IssueRepository, ProjectRepository


class IssueUseCase:
    def __init__(
        self,
        issue_repo: IssueRepository,
        project_repo: ProjectRepository,
        ai_service: AIService,
    ) -> None:
        self._issue_repo = issue_repo
        self._project_repo = project_repo
        self._ai_service = ai_service

    async def create(
        self, project_id: UUID, reporter_id: UUID, dto: CreateIssueDTO
    ) -> IssueResponseDTO:
        project = await self._project_repo.get_by_id(project_id)
        if not project:
            raise EntityNotFoundError("Project", str(project_id))

        issue = Issue(
            project_id=project_id,
            reporter_id=reporter_id,
            title=dto.title.strip(),
            description=dto.description,
            issue_type=dto.issue_type,
            priority=dto.priority,
            assignee_id=dto.assignee_id,
            parent_id=dto.parent_id,
            story_points=dto.story_points,
        )

        if dto.description:
            issue.ai_summary = await self._ai_service.summarize_issue(
                issue.title, issue.description
            )

        created = await self._issue_repo.create(issue)
        return IssueResponseDTO.model_validate(created)

    async def get_by_id(self, issue_id: UUID) -> IssueResponseDTO:
        issue = await self._issue_repo.get_by_id(issue_id)
        if not issue:
            raise EntityNotFoundError("Issue", str(issue_id))
        return IssueResponseDTO.model_validate(issue)

    async def update(self, issue_id: UUID, dto: UpdateIssueDTO) -> IssueResponseDTO:
        issue = await self._issue_repo.get_by_id(issue_id)
        if not issue:
            raise EntityNotFoundError("Issue", str(issue_id))

        if dto.title is not None:
            issue.title = dto.title.strip()
        if dto.description is not None:
            issue.description = dto.description
        if dto.priority is not None:
            issue.priority = dto.priority
        if dto.assignee_id is not None:
            issue.assignee_id = dto.assignee_id
        if dto.story_points is not None:
            issue.story_points = dto.story_points
        if dto.status is not None:
            issue.transition_to(dto.status)

        updated = await self._issue_repo.update(issue)
        return IssueResponseDTO.model_validate(updated)

    async def list_by_project(
        self,
        project_id: UUID,
        *,
        status: str | None = None,
        assignee_id: UUID | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> PaginatedIssuesDTO:
        project = await self._project_repo.get_by_id(project_id)
        if not project:
            raise EntityNotFoundError("Project", str(project_id))

        limit = min(max(limit, 1), 100)
        offset = max(offset, 0)

        items = await self._issue_repo.list_by_project(
            project_id,
            status=status,
            assignee_id=assignee_id,
            offset=offset,
            limit=limit,
        )
        total = await self._issue_repo.count_by_project(project_id)

        return PaginatedIssuesDTO(
            items=[IssueResponseDTO.model_validate(i) for i in items],
            total=total,
            offset=offset,
            limit=limit,
        )
