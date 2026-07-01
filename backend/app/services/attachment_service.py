"""Attachment business logic."""

from uuid import UUID

from app.core.enums import ActivityAction
from app.core.exceptions import ConflictError, NotFoundError
from app.models import ActivityLog, Attachment
from app.repositories.activity_repository import ActivityLogRepository
from app.repositories.attachment_repository import AttachmentRepository
from app.repositories.project_repository import ProjectRepository
from app.repositories.task_repository import TaskRepository
from app.schemas import AttachmentResponse, CreateAttachmentRequest


class AttachmentService:
    def __init__(
        self,
        attachment_repo: AttachmentRepository,
        task_repo: TaskRepository,
        project_repo: ProjectRepository,
        activity_repo: ActivityLogRepository,
    ) -> None:
        self._attachment_repo = attachment_repo
        self._task_repo = task_repo
        self._project_repo = project_repo
        self._activity_repo = activity_repo

    async def create(
        self, task_id: UUID, uploader_id: UUID, data: CreateAttachmentRequest
    ) -> AttachmentResponse:
        task = await self._task_repo.get_by_id(task_id)
        if not task or task.is_deleted:
            raise NotFoundError("Task", str(task_id))

        existing = await self._attachment_repo.get_by_storage_key(data.storage_key)
        if existing:
            raise ConflictError("Attachment with this storage key already exists")

        project = await self._project_repo.get_by_id(task.project_id)

        attachment = Attachment(
            task_id=task_id,
            uploaded_by=uploader_id,
            file_name=data.file_name,
            content_type=data.content_type,
            file_size=data.file_size,
            storage_key=data.storage_key,
        )
        created = await self._attachment_repo.create(attachment)

        await self._activity_repo.create(
            ActivityLog(
                organization_id=project.organization_id if project else None,
                project_id=task.project_id,
                task_id=task_id,
                actor_id=uploader_id,
                action=ActivityAction.ATTACHED.value,
                entity_type="attachment",
                entity_id=created.id,
                changes={"file_name": data.file_name},
            )
        )

        return AttachmentResponse.model_validate(created)

    async def list_by_task(self, task_id: UUID) -> list[AttachmentResponse]:
        task = await self._task_repo.get_by_id(task_id)
        if not task or task.is_deleted:
            raise NotFoundError("Task", str(task_id))

        attachments = await self._attachment_repo.list_by_task(task_id)
        return [AttachmentResponse.model_validate(a) for a in attachments]

    async def delete(self, attachment_id: UUID, user_id: UUID) -> None:
        attachment = await self._attachment_repo.get_by_id(attachment_id)
        if not attachment:
            raise NotFoundError("Attachment", str(attachment_id))
        if attachment.uploaded_by != user_id:
            from app.core.exceptions import AuthorizationError

            raise AuthorizationError("Only the uploader can delete this attachment")

        await self._attachment_repo.delete(attachment)
