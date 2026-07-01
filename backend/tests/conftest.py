"""Shared pytest fixtures for integration and API tests."""

import os
from collections.abc import AsyncGenerator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

import app.models  # noqa: F401 — register ORM models
from app.api.deps import get_ai_service, get_db
from app.core.config import get_settings
from app.database.base import Base
from app.llm.factory import get_llm_provider
from app.main import app
from app.services.ai_service import AIService
from tests.mocks.llm import MockLLMProvider

TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+asyncpg://issueflow:issueflow@localhost:5432/issueflow_test",
)


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", "integration: requires PostgreSQL")


@pytest.fixture(scope="session")
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
async def db_engine():
    engine = create_async_engine(TEST_DATABASE_URL, echo=False, pool_pre_ping=True)
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
            await conn.run_sync(Base.metadata.create_all)
        yield engine
    except OSError as exc:
        pytest.skip(f"PostgreSQL not available: {exc}")
    except Exception as exc:
        if "Connection refused" in str(exc) or "does not exist" in str(exc):
            pytest.skip(f"PostgreSQL not available: {exc}")
        raise
    finally:
        await engine.dispose()


@pytest.fixture
async def db_session(db_engine) -> AsyncGenerator[AsyncSession, None]:
    session_factory = async_sessionmaker(db_engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        yield session
        await session.rollback()


@pytest.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        try:
            yield db_session
            await db_session.commit()
        except Exception:
            await db_session.rollback()
            raise

    def override_ai_service() -> AIService:
        return AIService(MockLLMProvider())

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_ai_service] = override_ai_service

    get_settings.cache_clear()
    get_llm_provider.cache_clear()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
async def auth_headers(client: AsyncClient) -> dict[str, str]:
    """Register a user, login, and return Authorization headers."""
    email = "testuser@example.com"
    password = "SecurePass123!"

    await client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": "Test User", "password": password},
    )
    login_resp = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    token = login_resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
async def org_and_project(client: AsyncClient, auth_headers: dict[str, str]) -> dict:
    """Create organization and project, return IDs."""
    org_resp = await client.post(
        "/api/v1/organizations",
        json={"name": "Test Org", "slug": "test-org"},
        headers=auth_headers,
    )
    org_id = org_resp.json()["id"]

    project_resp = await client.post(
        f"/api/v1/organizations/{org_id}/projects",
        json={"name": "Test Project", "key": "TST", "description": "Test"},
        headers=auth_headers,
    )
    project_id = project_resp.json()["id"]

    return {"org_id": org_id, "project_id": project_id}
