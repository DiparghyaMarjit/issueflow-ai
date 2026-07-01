"""Task endpoints."""

from uuid import UUID

from fastapi import APIRouter, Query, status

from app.api.deps import CurrentUserId, TaskServiceDep
from app.schemas import (
    CreateTaskRequest,
    MessageResponse,
    PaginatedResponse,
    TaskResponse,
    UpdateTaskRequest,
)

router = APIRouter(tags=["tasks"])


@router.post(
    "/projects/{project_id}/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_task(
    project_id: UUID,
    data: CreateTaskRequest,
    user_id: CurrentUserId,
    service: TaskServiceDep,
) -> TaskResponse:
    return await service.create(project_id, user_id, data)


@router.get("/projects/{project_id}/tasks", response_model=PaginatedResponse[TaskResponse])
async def list_tasks(
    project_id: UUID,
    service: TaskServiceDep,
    status_filter: str | None = Query(default=None, alias="status"),
    assignee_id: UUID | None = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
) -> PaginatedResponse[TaskResponse]:
    return await service.list_by_project(
        project_id,
        status=status_filter,
        assignee_id=assignee_id,
        offset=offset,
        limit=limit,
    )


@router.get("/tasks/{task_id}", response_model=TaskResponse)
async def get_task(task_id: UUID, service: TaskServiceDep) -> TaskResponse:
    return await service.get_by_id(task_id)


@router.patch("/tasks/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: UUID,
    data: UpdateTaskRequest,
    user_id: CurrentUserId,
    service: TaskServiceDep,
) -> TaskResponse:
    return await service.update(task_id, user_id, data)


@router.delete("/tasks/{task_id}", response_model=MessageResponse)
async def delete_task(
    task_id: UUID,
    user_id: CurrentUserId,
    service: TaskServiceDep,
) -> MessageResponse:
    await service.delete(task_id, user_id)
    return MessageResponse(message="Task deleted successfully")
