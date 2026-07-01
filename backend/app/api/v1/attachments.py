"""Attachment endpoints."""

from uuid import UUID

from fastapi import APIRouter, status

from app.api.deps import AttachmentServiceDep, CurrentUserId
from app.schemas import (
    AttachmentResponse,
    CreateAttachmentRequest,
    MessageResponse,
)
from app.utils.storage import generate_storage_key

router = APIRouter(tags=["attachments"])


@router.post(
    "/tasks/{task_id}/attachments/presign",
    response_model=dict[str, str],
)
async def presign_upload(
    task_id: UUID,
    file_name: str,
    _user_id: CurrentUserId,
) -> dict[str, str]:
    storage_key = generate_storage_key(task_id, file_name)
    return {
        "storage_key": storage_key,
        "upload_url": f"s3://bucket/{storage_key}",
        "message": "Replace with real S3 presigned URL in production",
    }


@router.post(
    "/tasks/{task_id}/attachments",
    response_model=AttachmentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register_attachment(
    task_id: UUID,
    data: CreateAttachmentRequest,
    user_id: CurrentUserId,
    service: AttachmentServiceDep,
) -> AttachmentResponse:
    return await service.create(task_id, user_id, data)


@router.get("/tasks/{task_id}/attachments", response_model=list[AttachmentResponse])
async def list_attachments(
    task_id: UUID,
    service: AttachmentServiceDep,
) -> list[AttachmentResponse]:
    return await service.list_by_task(task_id)


@router.delete("/attachments/{attachment_id}", response_model=MessageResponse)
async def delete_attachment(
    attachment_id: UUID,
    user_id: CurrentUserId,
    service: AttachmentServiceDep,
) -> MessageResponse:
    await service.delete(attachment_id, user_id)
    return MessageResponse(message="Attachment deleted successfully")
