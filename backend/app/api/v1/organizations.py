"""Organization endpoints."""

from uuid import UUID

from fastapi import APIRouter, status

from app.api.deps import CurrentUserId, OrganizationServiceDep
from app.schemas import (
    CreateOrganizationRequest,
    OrganizationResponse,
    UpdateOrganizationRequest,
)

router = APIRouter(prefix="/organizations", tags=["organizations"])


@router.post("", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
async def create_organization(
    data: CreateOrganizationRequest,
    user_id: CurrentUserId,
    service: OrganizationServiceDep,
) -> OrganizationResponse:
    return await service.create(user_id, data)


@router.get("", response_model=list[OrganizationResponse])
async def list_organizations(
    user_id: CurrentUserId,
    service: OrganizationServiceDep,
) -> list[OrganizationResponse]:
    return await service.list_for_user(user_id)


@router.get("/{organization_id}", response_model=OrganizationResponse)
async def get_organization(
    organization_id: UUID,
    service: OrganizationServiceDep,
) -> OrganizationResponse:
    return await service.get_by_id(organization_id)


@router.patch("/{organization_id}", response_model=OrganizationResponse)
async def update_organization(
    organization_id: UUID,
    data: UpdateOrganizationRequest,
    user_id: CurrentUserId,
    service: OrganizationServiceDep,
) -> OrganizationResponse:
    return await service.update(organization_id, user_id, data)
