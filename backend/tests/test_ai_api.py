"""AI endpoint integration tests (mock LLM provider)."""

import pytest

pytestmark = pytest.mark.integration


@pytest.mark.asyncio
async def test_generate_task_description(client, auth_headers):
    response = await client.post(
        "/api/v1/ai/tasks/generate-description",
        json={
            "title": "Add OAuth login",
            "project_context": "Support Google and GitHub",
        },
        headers=auth_headers,
    )
    assert response.status_code == 200
    body = response.json()
    assert "description" in body
    assert body["meta"]["provider"] == "mock"


@pytest.mark.asyncio
async def test_summarize_comments(client, auth_headers):
    response = await client.post(
        "/api/v1/ai/comments/summarize",
        json={
            "task_title": "Release planning",
            "comments": "Alice: We should ship Friday.\nBob: Need QA first.",
        },
        headers=auth_headers,
    )
    assert response.status_code == 200
    body = response.json()
    assert "summary" in body
    assert body["meta"]["provider"] == "mock"


@pytest.mark.asyncio
async def test_analyze_bug(client, auth_headers):
    response = await client.post(
        "/api/v1/ai/bugs/analyze",
        json={
            "title": "500 on login",
            "description": "NullPointerException in AuthService",
            "steps_to_reproduce": "Submit empty password",
        },
        headers=auth_headers,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["severity"] == "high"
    assert body["meta"]["provider"] == "mock"


@pytest.mark.asyncio
async def test_suggest_priority(client, auth_headers):
    response = await client.post(
        "/api/v1/ai/tasks/suggest-priority",
        json={
            "title": "Payment gateway down",
            "description": "All checkout flows fail",
        },
        headers=auth_headers,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["priority"] == "high"
    assert body["meta"]["provider"] == "mock"


@pytest.mark.asyncio
async def test_estimate_complexity(client, auth_headers):
    response = await client.post(
        "/api/v1/ai/tasks/estimate-complexity",
        json={
            "title": "Migrate database schema",
            "description": "Add indexes and new columns",
        },
        headers=auth_headers,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["story_points"] == 5
    assert body["meta"]["provider"] == "mock"


@pytest.mark.asyncio
async def test_ai_requires_auth(client):
    response = await client.post(
        "/api/v1/ai/tasks/generate-description",
        json={"title": "Unauthorized"},
    )
    assert response.status_code == 401
