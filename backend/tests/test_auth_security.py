"""Auth security unit tests."""


from app.core.enums import UserRole
from app.core.security import (
    create_access_token,
    decode_access_token,
    generate_opaque_token,
    hash_password,
    hash_token,
    verify_password,
)


def test_password_hashing() -> None:
    hashed = hash_password("securepassword123")
    assert verify_password("securepassword123", hashed)
    assert not verify_password("wrongpassword", hashed)


def test_opaque_token_uniqueness() -> None:
    assert generate_opaque_token() != generate_opaque_token()


def test_token_hash_deterministic() -> None:
    assert hash_token("abc") == hash_token("abc")


def test_access_token_contains_role() -> None:
    from uuid import uuid4

    user_id = uuid4()
    token = create_access_token(user_id, UserRole.ADMIN)
    decoded_id, role = decode_access_token(token)
    assert decoded_id == user_id
    assert role == UserRole.ADMIN.value
