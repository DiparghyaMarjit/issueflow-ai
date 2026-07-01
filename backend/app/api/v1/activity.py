"""Activity log endpoints."""

from uuid import UUID

from fastapi import APIRouter, Query

from app.api.deps import ActivityServiceDep
from app.schemas import ActivityLogResponse, PaginatedResponse

router = APIRouter(tags=["activity"])


@router.get(
    "/projects/{project_id}/activity",
    response_model=PaginatedResponse[ActivityLogResponse],
)
async def list_project_activity(
    project_id: UUID,
    service: ActivityServiceDep,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
) -> PaginatedResponse[ActivityLogResponse]:
    return await service.list_by_project(project_id, offset=offset, limit=limit)


@router.get(
    "/tasks/{task_id}/activity",
    response_model=PaginatedResponse[ActivityLogResponse],
)
async def list_task_activity(
    task_id: UUID,
    service: ActivityServiceDep,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
) -> PaginatedResponse[ActivityLogResponse]:
    return await service.list_by_task(task_id, offset=offset, limit=limit)
