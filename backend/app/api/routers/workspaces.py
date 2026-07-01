"""Workspace routes."""

from uuid import UUID

from fastapi import APIRouter, status

from app.api.dependencies import CurrentUserId, WorkspaceUseCaseDep
from app.application.dto.schemas import CreateWorkspaceDTO, WorkspaceResponseDTO

router = APIRouter(prefix="/workspaces", tags=["workspaces"])


@router.post("", response_model=WorkspaceResponseDTO, status_code=status.HTTP_201_CREATED)
async def create_workspace(
    dto: CreateWorkspaceDTO,
    user_id: CurrentUserId,
    use_case: WorkspaceUseCaseDep,
) -> WorkspaceResponseDTO:
    return await use_case.create(user_id, dto)


@router.get("", response_model=list[WorkspaceResponseDTO])
async def list_workspaces(
    user_id: CurrentUserId,
    use_case: WorkspaceUseCaseDep,
) -> list[WorkspaceResponseDTO]:
    return await use_case.list_for_user(user_id)


@router.get("/{workspace_id}", response_model=WorkspaceResponseDTO)
async def get_workspace(
    workspace_id: UUID,
    use_case: WorkspaceUseCaseDep,
) -> WorkspaceResponseDTO:
    return await use_case.get_by_id(workspace_id)
