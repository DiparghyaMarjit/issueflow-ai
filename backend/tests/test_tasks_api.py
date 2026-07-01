"""Task API integration tests."""

import pytest

pytestmark = pytest.mark.integration


@pytest.fixture
async def task_id(client, auth_headers, org_and_project):
    project_id = org_and_project["project_id"]
    response = await client.post(
        f"/api/v1/projects/{project_id}/tasks",
        json={
            "title": "Fix login bug",
            "description": "Users cannot log in",
            "priority": "high",
        },
        headers=auth_headers,
    )
    return response.json()["id"]


@pytest.mark.asyncio
async def test_create_task(client, auth_headers, org_and_project):
    project_id = org_and_project["project_id"]

    response = await client.post(
        f"/api/v1/projects/{project_id}/tasks",
        json={
            "title": "Implement dashboard",
            "description": "Build overview page",
            "priority": "medium",
        },
        headers=auth_headers,
    )
    assert response.status_code == 201
    task = response.json()
    assert task["title"] == "Implement dashboard"
    assert task["status"] == "backlog"


@pytest.mark.asyncio
async def test_list_tasks_paginated(client, auth_headers, org_and_project, task_id):
    project_id = org_and_project["project_id"]

    response = await client.get(
        f"/api/v1/projects/{project_id}/tasks",
        headers=auth_headers,
    )
    assert response.status_code == 200
    page = response.json()
    assert page["total"] >= 1
    assert len(page["items"]) >= 1


@pytest.mark.asyncio
async def test_get_task(client, auth_headers, task_id):
    response = await client.get(f"/api/v1/tasks/{task_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["id"] == task_id


@pytest.mark.asyncio
async def test_update_task_status(client, auth_headers, task_id):
    response = await client.patch(
        f"/api/v1/tasks/{task_id}",
        json={"status": "in_progress"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["status"] == "in_progress"


@pytest.mark.asyncio
async def test_delete_task(client, auth_headers, org_and_project):
    project_id = org_and_project["project_id"]
    create = await client.post(
        f"/api/v1/projects/{project_id}/tasks",
        json={"title": "Temporary task", "priority": "low"},
        headers=auth_headers,
    )
    tid = create.json()["id"]

    delete = await client.delete(f"/api/v1/tasks/{tid}", headers=auth_headers)
    assert delete.status_code == 200

    get_resp = await client.get(f"/api/v1/tasks/{tid}", headers=auth_headers)
    assert get_resp.status_code == 404
