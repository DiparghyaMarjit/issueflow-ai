"""Email verification and password reset tokens."""

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import AuthToken


class AuthTokenRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, token: AuthToken) -> AuthToken:
        self._session.add(token)
        await self._session.flush()
        await self._session.refresh(token)
        return token

    async def get_valid(self, token_hash: str, token_type: str) -> AuthToken | None:
        now = datetime.now(UTC)
        stmt = select(AuthToken).where(
            AuthToken.token_hash == token_hash,
            AuthToken.token_type == token_type,
            AuthToken.used_at.is_(None),
            AuthToken.expires_at > now,
        )
        return await self._session.scalar(stmt)

    async def mark_used(self, token_id: UUID) -> None:
        stmt = (
            update(AuthToken)
            .where(AuthToken.id == token_id)
            .values(used_at=datetime.now(UTC))
        )
        await self._session.execute(stmt)

    async def invalidate_user_tokens(self, user_id: UUID, token_type: str) -> None:
        stmt = (
            update(AuthToken)
            .where(
                AuthToken.user_id == user_id,
                AuthToken.token_type == token_type,
                AuthToken.used_at.is_(None),
            )
            .values(used_at=datetime.now(UTC))
        )
        await self._session.execute(stmt)
