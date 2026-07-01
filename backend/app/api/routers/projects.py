"""Project routes."""

from uuid import UUID

from fastapi import APIRouter, status

from app.api.dependencies import ProjectUseCaseDep
from app.application.dto.schemas import CreateProjectDTO, ProjectResponseDTO

router = APIRouter(prefix="/workspaces/{workspace_id}/projects", tags=["projects"])


@router.post("", response_model=ProjectResponseDTO, status_code=status.HTTP_201_CREATED)
async def create_project(
    workspace_id: UUID,
    dto: CreateProjectDTO,
    use_case: ProjectUseCaseDep,
) -> ProjectResponseDTO:
    return await use_case.create(workspace_id, dto)


@router.get("", response_model=list[ProjectResponseDTO])
async def list_projects(
    workspace_id: UUID,
    use_case: ProjectUseCaseDep,
) -> list[ProjectResponseDTO]:
    return await use_case.list_by_workspace(workspace_id)
