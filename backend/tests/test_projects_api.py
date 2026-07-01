"""Project API integration tests."""

import pytest

pytestmark = pytest.mark.integration


@pytest.mark.asyncio
async def test_create_project(client, auth_headers):
    org = await client.post(
        "/api/v1/organizations",
        json={"name": "Acme Corp", "slug": "acme-corp"},
        headers=auth_headers,
    )
    org_id = org.json()["id"]

    response = await client.post(
        f"/api/v1/organizations/{org_id}/projects",
        json={"name": "Platform", "key": "PLT", "description": "Core platform"},
        headers=auth_headers,
    )
    assert response.status_code == 201
    project = response.json()
    assert project["name"] == "Platform"
    assert project["key"] == "PLT"
    assert project["organization_id"] == org_id


@pytest.mark.asyncio
async def test_list_projects(client, auth_headers, org_and_project):
    org_id = org_and_project["org_id"]

    response = await client.get(
        f"/api/v1/organizations/{org_id}/projects",
        headers=auth_headers,
    )
    assert response.status_code == 200
    projects = response.json()
    assert len(projects) >= 1
    assert projects[0]["key"] == "TST"


@pytest.mark.asyncio
async def test_get_project(client, auth_headers, org_and_project):
    project_id = org_and_project["project_id"]

    response = await client.get(
        f"/api/v1/projects/{project_id}",
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["id"] == project_id


@pytest.mark.asyncio
async def test_update_project(client, auth_headers, org_and_project):
    project_id = org_and_project["project_id"]

    response = await client.patch(
        f"/api/v1/projects/{project_id}",
        json={"name": "Updated Project", "description": "New description"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Updated Project"


@pytest.mark.asyncio
async def test_create_project_requires_auth(client, org_and_project):
    org_id = org_and_project["org_id"]
    response = await client.post(
        f"/api/v1/organizations/{org_id}/projects",
        json={"name": "No Auth", "key": "NA"},
    )
    assert response.status_code == 401
