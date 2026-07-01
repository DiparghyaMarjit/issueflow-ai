"""Comment endpoints."""

from uuid import UUID

from fastapi import APIRouter, status

from app.api.deps import CommentServiceDep, CurrentUserId
from app.schemas import CommentResponse, CreateCommentRequest, MessageResponse, UpdateCommentRequest

router = APIRouter(tags=["comments"])


@router.post(
    "/tasks/{task_id}/comments",
    response_model=CommentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_comment(
    task_id: UUID,
    data: CreateCommentRequest,
    user_id: CurrentUserId,
    service: CommentServiceDep,
) -> CommentResponse:
    return await service.create(task_id, user_id, data)


@router.get("/tasks/{task_id}/comments", response_model=list[CommentResponse])
async def list_comments(
    task_id: UUID,
    service: CommentServiceDep,
) -> list[CommentResponse]:
    return await service.list_by_task(task_id)


@router.patch("/comments/{comment_id}", response_model=CommentResponse)
async def update_comment(
    comment_id: UUID,
    data: UpdateCommentRequest,
    user_id: CurrentUserId,
    service: CommentServiceDep,
) -> CommentResponse:
    return await service.update(comment_id, user_id, data)


@router.delete("/comments/{comment_id}", response_model=MessageResponse)
async def delete_comment(
    comment_id: UUID,
    user_id: CurrentUserId,
    service: CommentServiceDep,
) -> MessageResponse:
    await service.delete(comment_id, user_id)
    return MessageResponse(message="Comment deleted successfully")
