"""Authentication routes."""

from fastapi import APIRouter, status

from app.api.dependencies import AuthUseCaseDep, CurrentUserId
from app.application.dto.schemas import (
    LoginDTO,
    RegisterUserDTO,
    TokenDTO,
    UserResponseDTO,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserResponseDTO, status_code=status.HTTP_201_CREATED)
async def register(dto: RegisterUserDTO, use_case: AuthUseCaseDep) -> UserResponseDTO:
    return await use_case.register(dto)


@router.post("/login", response_model=TokenDTO)
async def login(dto: LoginDTO, use_case: AuthUseCaseDep) -> TokenDTO:
    return await use_case.login(dto)


@router.get("/me", response_model=UserResponseDTO)
async def get_me(user_id: CurrentUserId, use_case: AuthUseCaseDep) -> UserResponseDTO:
    return await use_case.get_current_user(user_id)
