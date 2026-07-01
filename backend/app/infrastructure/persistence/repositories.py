"""SQLAlchemy repository implementations."""

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.models import Issue, Project, User, Workspace
from app.domain.repositories.interfaces import (
    IssueRepository,
    ProjectRepository,
    UserRepository,
    WorkspaceRepository,
)
from app.infrastructure.persistence.models import (
    IssueModel,
    ProjectModel,
    UserModel,
    WorkspaceModel,
)


class SQLAlchemyUserRepository(UserRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, user_id: UUID) -> User | None:
        result = await self._session.get(UserModel, user_id)
        return result.to_entity() if result else None

    async def get_by_email(self, email: str) -> User | None:
        stmt = select(UserModel).where(UserModel.email == email)
        result = await self._session.scalar(stmt)
        return result.to_entity() if result else None

    async def create(self, user: User) -> User:
        model = UserModel.from_entity(user)
        self._session.add(model)
        await self._session.flush()
        return model.to_entity()


class SQLAlchemyWorkspaceRepository(WorkspaceRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, workspace_id: UUID) -> Workspace | None:
        result = await self._session.get(WorkspaceModel, workspace_id)
        return result.to_entity() if result else None

    async def get_by_slug(self, slug: str) -> Workspace | None:
        stmt = select(WorkspaceModel).where(WorkspaceModel.slug == slug)
        result = await self._session.scalar(stmt)
        return result.to_entity() if result else None

    async def create(self, workspace: Workspace) -> Workspace:
        model = WorkspaceModel(
            id=workspace.id,
            name=workspace.name,
            slug=workspace.slug,
            owner_id=workspace.owner_id,
            description=workspace.description,
            created_at=workspace.created_at,
            updated_at=workspace.updated_at,
        )
        self._session.add(model)
        await self._session.flush()
        return model.to_entity()

    async def list_by_owner(self, owner_id: UUID) -> list[Workspace]:
        stmt = (
            select(WorkspaceModel)
            .where(WorkspaceModel.owner_id == owner_id)
            .order_by(WorkspaceModel.created_at.desc())
        )
        results = await self._session.scalars(stmt)
        return [w.to_entity() for w in results.all()]


class SQLAlchemyProjectRepository(ProjectRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, project_id: UUID) -> Project | None:
        result = await self._session.get(ProjectModel, project_id)
        return result.to_entity() if result else None

    async def get_by_key(self, workspace_id: UUID, key: str) -> Project | None:
        stmt = select(ProjectModel).where(
            ProjectModel.workspace_id == workspace_id,
            ProjectModel.key == key,
        )
        result = await self._session.scalar(stmt)
        return result.to_entity() if result else None

    async def create(self, project: Project) -> Project:
        model = ProjectModel(
            id=project.id,
            workspace_id=project.workspace_id,
            name=project.name,
            key=project.key,
            description=project.description,
            created_at=project.created_at,
            updated_at=project.updated_at,
        )
        self._session.add(model)
        await self._session.flush()
        return model.to_entity()

    async def list_by_workspace(self, workspace_id: UUID) -> list[Project]:
        stmt = (
            select(ProjectModel)
            .where(ProjectModel.workspace_id == workspace_id)
            .order_by(ProjectModel.created_at.desc())
        )
        results = await self._session.scalars(stmt)
        return [p.to_entity() for p in results.all()]


class SQLAlchemyIssueRepository(IssueRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, issue_id: UUID) -> Issue | None:
        result = await self._session.get(IssueModel, issue_id)
        return result.to_entity() if result else None

    async def create(self, issue: Issue) -> Issue:
        model = IssueModel.from_entity(issue)
        self._session.add(model)
        await self._session.flush()
        return model.to_entity()

    async def update(self, issue: Issue) -> Issue:
        model = await self._session.get(IssueModel, issue.id)
        if not model:
            raise ValueError(f"Issue {issue.id} not found in persistence layer")

        model.title = issue.title
        model.description = issue.description
        model.status = issue.status.value
        model.priority = issue.priority.value
        model.assignee_id = issue.assignee_id
        model.story_points = issue.story_points
        model.ai_summary = issue.ai_summary
        model.updated_at = issue.updated_at

        await self._session.flush()
        return model.to_entity()

    async def list_by_project(
        self,
        project_id: UUID,
        *,
        status: str | None = None,
        assignee_id: UUID | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> list[Issue]:
        stmt = select(IssueModel).where(IssueModel.project_id == project_id)

        if status:
            stmt = stmt.where(IssueModel.status == status)
        if assignee_id:
            stmt = stmt.where(IssueModel.assignee_id == assignee_id)

        stmt = stmt.order_by(IssueModel.created_at.desc()).offset(offset).limit(limit)
        results = await self._session.scalars(stmt)
        return [i.to_entity() for i in results.all()]

    async def count_by_project(self, project_id: UUID) -> int:
        stmt = (
            select(func.count())
            .select_from(IssueModel)
            .where(IssueModel.project_id == project_id)
        )
        result = await self._session.scalar(stmt)
        return result or 0
