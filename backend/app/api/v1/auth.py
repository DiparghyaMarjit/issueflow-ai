"""Authentication endpoints."""

from fastapi import APIRouter, status

from app.api.deps import AuthServiceDep, CurrentUser
from app.core.rbac import AdminUser
from app.schemas import (
    ForgotPasswordRequest,
    LoginRequest,
    LogoutRequest,
    MessageResponse,
    RefreshTokenRequest,
    RegisterRequest,
    RegisterResponse,
    ResendVerificationRequest,
    ResetPasswordRequest,
    TokenResponse,
    UserResponse,
    VerifyEmailRequest,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
async def register(data: RegisterRequest, service: AuthServiceDep) -> RegisterResponse:
    return await service.register(data)


@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest, service: AuthServiceDep) -> TokenResponse:
    return await service.login(data)


@router.post("/logout", response_model=MessageResponse)
async def logout(data: LogoutRequest, service: AuthServiceDep) -> MessageResponse:
    return await service.logout(data.refresh_token)


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(data: RefreshTokenRequest, service: AuthServiceDep) -> TokenResponse:
    return await service.refresh(data.refresh_token)


@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password(
    data: ForgotPasswordRequest, service: AuthServiceDep
) -> MessageResponse:
    return await service.forgot_password(data)


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(data: ResetPasswordRequest, service: AuthServiceDep) -> MessageResponse:
    return await service.reset_password(data)


@router.post("/verify-email", response_model=MessageResponse)
async def verify_email(data: VerifyEmailRequest, service: AuthServiceDep) -> MessageResponse:
    return await service.verify_email(data)


@router.post("/resend-verification", response_model=MessageResponse)
async def resend_verification(
    data: ResendVerificationRequest, service: AuthServiceDep
) -> MessageResponse:
    return await service.resend_verification(data.email)


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: CurrentUser, service: AuthServiceDep) -> UserResponse:
    return await service.get_current_user(current_user.id)


@router.get("/admin/ping", response_model=MessageResponse)
async def admin_ping(_admin: AdminUser) -> MessageResponse:
    return MessageResponse(message="Admin access granted")
