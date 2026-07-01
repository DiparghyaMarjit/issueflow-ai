"""Project endpoints."""

from uuid import UUID

from fastapi import APIRouter, status

from app.api.deps import CurrentUserId, ProjectServiceDep
from app.schemas import CreateProjectRequest, ProjectResponse, UpdateProjectRequest

router = APIRouter(tags=["projects"])


@router.post(
    "/organizations/{organization_id}/projects",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_project(
    organization_id: UUID,
    data: CreateProjectRequest,
    user_id: CurrentUserId,
    service: ProjectServiceDep,
) -> ProjectResponse:
    return await service.create(organization_id, user_id, data)


@router.get(
    "/organizations/{organization_id}/projects",
    response_model=list[ProjectResponse],
)
async def list_projects(
    organization_id: UUID,
    service: ProjectServiceDep,
) -> list[ProjectResponse]:
    return await service.list_by_organization(organization_id)


@router.get("/projects/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: UUID,
    service: ProjectServiceDep,
) -> ProjectResponse:
    return await service.get_by_id(project_id)


@router.patch("/projects/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: UUID,
    data: UpdateProjectRequest,
    user_id: CurrentUserId,
    service: ProjectServiceDep,
) -> ProjectResponse:
    return await service.update(project_id, user_id, data)
