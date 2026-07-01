"""Issue routes."""

from uuid import UUID

from fastapi import APIRouter, Query, status

from app.api.dependencies import CurrentUserId, IssueUseCaseDep
from app.application.dto.schemas import (
    CreateIssueDTO,
    IssueResponseDTO,
    PaginatedIssuesDTO,
    UpdateIssueDTO,
)

router = APIRouter(prefix="/projects/{project_id}/issues", tags=["issues"])


@router.post("", response_model=IssueResponseDTO, status_code=status.HTTP_201_CREATED)
async def create_issue(
    project_id: UUID,
    dto: CreateIssueDTO,
    user_id: CurrentUserId,
    use_case: IssueUseCaseDep,
) -> IssueResponseDTO:
    return await use_case.create(project_id, user_id, dto)


@router.get("", response_model=PaginatedIssuesDTO)
async def list_issues(
    project_id: UUID,
    use_case: IssueUseCaseDep,
    status_filter: str | None = Query(default=None, alias="status"),
    assignee_id: UUID | None = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
) -> PaginatedIssuesDTO:
    return await use_case.list_by_project(
        project_id,
        status=status_filter,
        assignee_id=assignee_id,
        offset=offset,
        limit=limit,
    )


@router.get("/{issue_id}", response_model=IssueResponseDTO)
async def get_issue(
    project_id: UUID,
    issue_id: UUID,
    use_case: IssueUseCaseDep,
) -> IssueResponseDTO:
    return await use_case.get_by_id(issue_id)


@router.patch("/{issue_id}", response_model=IssueResponseDTO)
async def update_issue(
    project_id: UUID,
    issue_id: UUID,
    dto: UpdateIssueDTO,
    use_case: IssueUseCaseDep,
) -> IssueResponseDTO:
    return await use_case.update(issue_id, dto)
