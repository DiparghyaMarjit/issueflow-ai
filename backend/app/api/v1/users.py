"""User management endpoints."""

from fastapi import APIRouter

from app.api.deps import CurrentUserId, UserServiceDep
from app.schemas import ChangePasswordRequest, MessageResponse, UpdateUserRequest, UserResponse

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserResponse)
async def get_profile(user_id: CurrentUserId, service: UserServiceDep) -> UserResponse:
    return await service.get_profile(user_id)


@router.patch("/me", response_model=UserResponse)
async def update_profile(
    data: UpdateUserRequest,
    user_id: CurrentUserId,
    service: UserServiceDep,
) -> UserResponse:
    return await service.update_profile(user_id, data)


@router.patch("/me/password", response_model=MessageResponse)
async def change_password(
    data: ChangePasswordRequest,
    user_id: CurrentUserId,
    service: UserServiceDep,
) -> MessageResponse:
    await service.change_password(user_id, data)
    return MessageResponse(message="Password updated successfully")
