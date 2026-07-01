"""Notification endpoints."""

from uuid import UUID

from fastapi import APIRouter, Query

from app.api.deps import CurrentUserId, NotificationServiceDep
from app.schemas import (
    MessageResponse,
    NotificationResponse,
    PaginatedResponse,
    UnreadCountResponse,
)

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("", response_model=PaginatedResponse[NotificationResponse])
async def list_notifications(
    user_id: CurrentUserId,
    service: NotificationServiceDep,
    unread_only: bool = Query(default=False),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
) -> PaginatedResponse[NotificationResponse]:
    return await service.list_for_user(
        user_id, unread_only=unread_only, offset=offset, limit=limit
    )


@router.get("/unread-count", response_model=UnreadCountResponse)
async def unread_count(
    user_id: CurrentUserId,
    service: NotificationServiceDep,
) -> UnreadCountResponse:
    return await service.unread_count(user_id)


@router.patch("/{notification_id}/read", response_model=NotificationResponse)
async def mark_read(
    notification_id: UUID,
    user_id: CurrentUserId,
    service: NotificationServiceDep,
) -> NotificationResponse:
    return await service.mark_read(notification_id, user_id)


@router.patch("/read-all", response_model=MessageResponse)
async def mark_all_read(
    user_id: CurrentUserId,
    service: NotificationServiceDep,
) -> MessageResponse:
    count = await service.mark_all_read(user_id)
    return MessageResponse(message=f"Marked {count} notifications as read")
