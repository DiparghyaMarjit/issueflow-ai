"""Authentication business logic."""

from datetime import UTC, datetime, timedelta
from uuid import UUID

from app.core.config import get_settings
from app.core.enums import AuthTokenType, UserRole
from app.core.exceptions import AuthenticationError, ConflictError, NotFoundError, ValidationError
from app.core.security import (
    create_access_token,
    generate_opaque_token,
    hash_password,
    hash_token,
    verify_password,
)
from app.models import AuthToken, RefreshToken, User
from app.repositories.auth_token_repository import AuthTokenRepository
from app.repositories.refresh_token_repository import RefreshTokenRepository
from app.repositories.user_repository import UserRepository
from app.schemas import (
    ForgotPasswordRequest,
    LoginRequest,
    MessageResponse,
    RegisterRequest,
    RegisterResponse,
    ResetPasswordRequest,
    TokenResponse,
    UserResponse,
    VerifyEmailRequest,
)
from app.services.email_service import EmailService

settings = get_settings()


class AuthService:
    def __init__(
        self,
        user_repo: UserRepository,
        refresh_repo: RefreshTokenRepository,
        auth_token_repo: AuthTokenRepository,
        email_service: EmailService,
    ) -> None:
        self._user_repo = user_repo
        self._refresh_repo = refresh_repo
        self._auth_token_repo = auth_token_repo
        self._email = email_service

    async def register(self, data: RegisterRequest) -> RegisterResponse:
        existing = await self._user_repo.get_by_email(data.email.lower())
        if existing:
            raise ConflictError("User with this email already exists")

        user = User(
            email=data.email.lower(),
            full_name=data.full_name.strip(),
            hashed_password=hash_password(data.password),
            role=UserRole.USER.value,
            is_email_verified=not settings.require_email_verification,
            email_verified_at=(
                datetime.now(UTC) if not settings.require_email_verification else None
            ),
        )
        created = await self._user_repo.create(user)

        if settings.require_email_verification:
            await self._send_verification_email(created)

        return RegisterResponse(
            user=UserResponse.model_validate(created),
            message=(
                "Account created. Please check your email to verify your account."
                if settings.require_email_verification
                else "Account created successfully."
            ),
        )

    async def login(self, data: LoginRequest) -> TokenResponse:
        user = await self._user_repo.get_by_email(data.email.lower())
        if not user or not verify_password(data.password, user.hashed_password):
            raise AuthenticationError()

        if not user.is_active:
            raise AuthenticationError("Account is deactivated")

        if settings.require_email_verification and not user.is_email_verified:
            raise AuthenticationError("Please verify your email before signing in")

        return await self._issue_token_pair(user)

    async def logout(self, refresh_token: str) -> MessageResponse:
        token_hash = hash_token(refresh_token)
        stored = await self._refresh_repo.get_valid_by_hash(token_hash)
        if stored:
            await self._refresh_repo.revoke(stored.id)
        return MessageResponse(message="Logged out successfully")

    async def refresh(self, refresh_token: str) -> TokenResponse:
        token_hash = hash_token(refresh_token)
        stored = await self._refresh_repo.get_valid_by_hash(token_hash)
        if not stored:
            raise AuthenticationError("Invalid or expired refresh token")

        user = await self._user_repo.get_by_id(stored.user_id)
        if not user or not user.is_active:
            raise AuthenticationError("Invalid refresh token")

        await self._refresh_repo.revoke(stored.id)
        return await self._issue_token_pair(user)

    async def forgot_password(self, data: ForgotPasswordRequest) -> MessageResponse:
        user = await self._user_repo.get_by_email(data.email.lower())
        if user and user.is_active:
            await self._auth_token_repo.invalidate_user_tokens(
                user.id, AuthTokenType.PASSWORD_RESET.value
            )
            raw_token = generate_opaque_token()
            await self._auth_token_repo.create(
                AuthToken(
                    user_id=user.id,
                    token_hash=hash_token(raw_token),
                    token_type=AuthTokenType.PASSWORD_RESET.value,
                    expires_at=datetime.now(UTC)
                    + timedelta(hours=settings.password_reset_expire_hours),
                )
            )
            reset_url = f"{settings.frontend_url}/reset-password?token={raw_token}"
            await self._email.send_password_reset_email(user.email, reset_url)

        return MessageResponse(
            message="If an account exists with that email, a reset link has been sent."
        )

    async def reset_password(self, data: ResetPasswordRequest) -> MessageResponse:
        token_hash = hash_token(data.token)
        stored = await self._auth_token_repo.get_valid(
            token_hash, AuthTokenType.PASSWORD_RESET.value
        )
        if not stored:
            raise ValidationError("Invalid or expired reset token")

        user = await self._user_repo.get_by_id(stored.user_id)
        if not user:
            raise NotFoundError("User", str(stored.user_id))

        user.hashed_password = hash_password(data.new_password)
        await self._user_repo.update(user)
        await self._auth_token_repo.mark_used(stored.id)
        await self._refresh_repo.revoke_all_for_user(user.id)

        return MessageResponse(message="Password reset successfully. Please sign in.")

    async def verify_email(self, data: VerifyEmailRequest) -> MessageResponse:
        token_hash = hash_token(data.token)
        stored = await self._auth_token_repo.get_valid(
            token_hash, AuthTokenType.EMAIL_VERIFICATION.value
        )
        if not stored:
            raise ValidationError("Invalid or expired verification token")

        user = await self._user_repo.get_by_id(stored.user_id)
        if not user:
            raise NotFoundError("User", str(stored.user_id))

        user.is_email_verified = True
        user.email_verified_at = datetime.now(UTC)
        await self._user_repo.update(user)
        await self._auth_token_repo.mark_used(stored.id)

        return MessageResponse(message="Email verified successfully. You can now sign in.")

    async def resend_verification(self, email: str) -> MessageResponse:
        user = await self._user_repo.get_by_email(email.lower())
        if user and user.is_active and not user.is_email_verified:
            await self._send_verification_email(user)

        return MessageResponse(
            message="If an unverified account exists, a verification email has been sent."
        )

    async def get_current_user(self, user_id: UUID) -> UserResponse:
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundError("User", str(user_id))
        return UserResponse.model_validate(user)

    async def _issue_token_pair(self, user: User) -> TokenResponse:
        raw_refresh = generate_opaque_token()
        await self._refresh_repo.create(
            RefreshToken(
                user_id=user.id,
                token_hash=hash_token(raw_refresh),
                expires_at=datetime.now(UTC)
                + timedelta(days=settings.refresh_token_expire_days),
            )
        )
        access = create_access_token(user.id, UserRole(user.role))
        return TokenResponse(access_token=access, refresh_token=raw_refresh)

    async def _send_verification_email(self, user: User) -> None:
        await self._auth_token_repo.invalidate_user_tokens(
            user.id, AuthTokenType.EMAIL_VERIFICATION.value
        )
        raw_token = generate_opaque_token()
        await self._auth_token_repo.create(
            AuthToken(
                user_id=user.id,
                token_hash=hash_token(raw_token),
                token_type=AuthTokenType.EMAIL_VERIFICATION.value,
                expires_at=datetime.now(UTC)
                + timedelta(hours=settings.email_verification_expire_hours),
            )
        )
        verify_url = f"{settings.frontend_url}/verify-email?token={raw_token}"
        await self._email.send_verification_email(user.email, verify_url)
