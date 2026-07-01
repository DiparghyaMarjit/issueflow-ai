"""Comment API integration tests."""

import pytest

pytestmark = pytest.mark.integration


@pytest.fixture
async def task_id(client, auth_headers, org_and_project):
    project_id = org_and_project["project_id"]
    response = await client.post(
        f"/api/v1/projects/{project_id}/tasks",
        json={"title": "Comment test task", "priority": "medium"},
        headers=auth_headers,
    )
    return response.json()["id"]


@pytest.mark.asyncio
async def test_create_comment(client, auth_headers, task_id):
    response = await client.post(
        f"/api/v1/tasks/{task_id}/comments",
        json={"body": "This looks like a race condition."},
        headers=auth_headers,
    )
    assert response.status_code == 201
    comment = response.json()
    assert comment["body"] == "This looks like a race condition."
    assert comment["task_id"] == task_id


@pytest.mark.asyncio
async def test_list_comments(client, auth_headers, task_id):
    await client.post(
        f"/api/v1/tasks/{task_id}/comments",
        json={"body": "First comment"},
        headers=auth_headers,
    )

    response = await client.get(
        f"/api/v1/tasks/{task_id}/comments",
        headers=auth_headers,
    )
    assert response.status_code == 200
    comments = response.json()
    assert len(comments) >= 1


@pytest.mark.asyncio
async def test_update_comment(client, auth_headers, task_id):
    create = await client.post(
        f"/api/v1/tasks/{task_id}/comments",
        json={"body": "Original text"},
        headers=auth_headers,
    )
    comment_id = create.json()["id"]

    response = await client.patch(
        f"/api/v1/comments/{comment_id}",
        json={"body": "Updated text"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["body"] == "Updated text"


@pytest.mark.asyncio
async def test_delete_comment(client, auth_headers, task_id):
    create = await client.post(
        f"/api/v1/tasks/{task_id}/comments",
        json={"body": "To be deleted"},
        headers=auth_headers,
    )
    comment_id = create.json()["id"]

    delete = await client.delete(
        f"/api/v1/comments/{comment_id}",
        headers=auth_headers,
    )
    assert delete.status_code == 200
