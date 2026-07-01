"""JWT, password hashing, and secure token utilities."""

import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import get_settings
from app.core.enums import UserRole
from app.core.exceptions import AuthenticationError

settings = get_settings()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def generate_opaque_token() -> str:
    return secrets.token_urlsafe(48)


def create_access_token(
    subject: UUID,
    role: UserRole | str = UserRole.USER,
    extra_claims: dict[str, Any] | None = None,
) -> str:
    expire = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)
    payload: dict[str, Any] = {
        "sub": str(subject),
        "role": role.value if isinstance(role, UserRole) else role,
        "exp": expire,
        "type": "access",
    }
    if extra_claims:
        payload.update(extra_claims)
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def decode_access_token(token: str) -> tuple[UUID, str]:
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        if payload.get("type") != "access":
            raise AuthenticationError("Invalid token type")
        subject = payload.get("sub")
        role = payload.get("role", UserRole.USER.value)
        if not subject:
            raise AuthenticationError("Invalid token payload")
        return UUID(subject), str(role)
    except (JWTError, ValueError) as exc:
        raise AuthenticationError("Invalid or expired token") from exc


def decode_token(token: str, expected_type: str = "access") -> UUID:
    if expected_type != "access":
        raise AuthenticationError("Unsupported token type")
    user_id, _ = decode_access_token(token)
    return user_id
