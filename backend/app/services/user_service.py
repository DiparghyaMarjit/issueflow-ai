"""User management business logic."""

from uuid import UUID

from app.core.exceptions import AuthenticationError, NotFoundError
from app.core.security import hash_password, verify_password
from app.repositories.user_repository import UserRepository
from app.schemas import ChangePasswordRequest, UpdateUserRequest, UserResponse


class UserService:
    def __init__(self, user_repo: UserRepository) -> None:
        self._user_repo = user_repo

    async def get_profile(self, user_id: UUID) -> UserResponse:
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundError("User", str(user_id))
        return UserResponse.model_validate(user)

    async def update_profile(self, user_id: UUID, data: UpdateUserRequest) -> UserResponse:
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundError("User", str(user_id))

        if data.full_name is not None:
            user.full_name = data.full_name.strip()
        if data.avatar_url is not None:
            user.avatar_url = data.avatar_url

        updated = await self._user_repo.update(user)
        return UserResponse.model_validate(updated)

    async def change_password(self, user_id: UUID, data: ChangePasswordRequest) -> None:
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundError("User", str(user_id))

        if not verify_password(data.current_password, user.hashed_password):
            raise AuthenticationError("Current password is incorrect")

        user.hashed_password = hash_password(data.new_password)
        await self._user_repo.update(user)
