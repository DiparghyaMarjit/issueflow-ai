"""Authentication use cases."""

from uuid import UUID

from app.application.dto.schemas import (
    LoginDTO,
    RegisterUserDTO,
    TokenDTO,
    UserResponseDTO,
)
from app.domain.entities.models import User
from app.domain.exceptions import (
    AuthenticationError,
    DuplicateEntityError,
    EntityNotFoundError,
)
from app.domain.repositories.interfaces import UserRepository
from app.infrastructure.security.jwt import create_token_pair
from app.infrastructure.security.password import hash_password, verify_password


class AuthUseCase:
    def __init__(self, user_repo: UserRepository) -> None:
        self._user_repo = user_repo

    async def register(self, dto: RegisterUserDTO) -> UserResponseDTO:
        existing = await self._user_repo.get_by_email(dto.email.lower())
        if existing:
            raise DuplicateEntityError("User", "email")

        user = User(
            email=dto.email.lower(),
            full_name=dto.full_name.strip(),
            hashed_password=hash_password(dto.password),
        )
        created = await self._user_repo.create(user)
        return UserResponseDTO.model_validate(created)

    async def login(self, dto: LoginDTO) -> TokenDTO:
        user = await self._user_repo.get_by_email(dto.email.lower())
        if not user or not verify_password(dto.password, user.hashed_password):
            raise AuthenticationError()

        if not user.is_active:
            raise AuthenticationError("Account is deactivated")

        tokens = create_token_pair(user.id)
        return TokenDTO(**tokens)

    async def get_current_user(self, user_id: UUID) -> UserResponseDTO:
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            raise EntityNotFoundError("User", str(user_id))
        return UserResponseDTO.model_validate(user)
