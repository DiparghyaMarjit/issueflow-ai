"""Notification business logic."""

from uuid import UUID

from app.core.exceptions import NotFoundError
from app.repositories.notification_repository import NotificationRepository
from app.schemas import NotificationResponse, PaginatedResponse, UnreadCountResponse
from app.utils.pagination import build_paginated_response


class NotificationService:
    def __init__(self, notification_repo: NotificationRepository) -> None:
        self._notification_repo = notification_repo

    async def list_for_user(
        self,
        user_id: UUID,
        *,
        unread_only: bool = False,
        offset: int = 0,
        limit: int = 50,
    ) -> PaginatedResponse[NotificationResponse]:
        limit = min(max(limit, 1), 100)
        offset = max(offset, 0)

        notifications = await self._notification_repo.list_for_user(
            user_id, unread_only=unread_only, offset=offset, limit=limit
        )
        total = len(notifications)

        return build_paginated_response(
            items=[NotificationResponse.model_validate(n) for n in notifications],
            total=total,
            offset=offset,
            limit=limit,
        )

    async def unread_count(self, user_id: UUID) -> UnreadCountResponse:
        count = await self._notification_repo.count_unread(user_id)
        return UnreadCountResponse(count=count)

    async def mark_read(self, notification_id: UUID, user_id: UUID) -> NotificationResponse:
        notification = await self._notification_repo.mark_read(notification_id, user_id)
        if not notification:
            raise NotFoundError("Notification", str(notification_id))
        return NotificationResponse.model_validate(notification)

    async def mark_all_read(self, user_id: UUID) -> int:
        return await self._notification_repo.mark_all_read(user_id)
