"""Repository interfaces — dependency inversion for persistence."""

from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.entities.models import Issue, Project, User, Workspace


class UserRepository(ABC):
    @abstractmethod
    async def get_by_id(self, user_id: UUID) -> User | None: ...

    @abstractmethod
    async def get_by_email(self, email: str) -> User | None: ...

    @abstractmethod
    async def create(self, user: User) -> User: ...


class WorkspaceRepository(ABC):
    @abstractmethod
    async def get_by_id(self, workspace_id: UUID) -> Workspace | None: ...

    @abstractmethod
    async def get_by_slug(self, slug: str) -> Workspace | None: ...

    @abstractmethod
    async def create(self, workspace: Workspace) -> Workspace: ...

    @abstractmethod
    async def list_by_owner(self, owner_id: UUID) -> list[Workspace]: ...


class ProjectRepository(ABC):
    @abstractmethod
    async def get_by_id(self, project_id: UUID) -> Project | None: ...

    @abstractmethod
    async def get_by_key(self, workspace_id: UUID, key: str) -> Project | None: ...

    @abstractmethod
    async def create(self, project: Project) -> Project: ...

    @abstractmethod
    async def list_by_workspace(self, workspace_id: UUID) -> list[Project]: ...


class IssueRepository(ABC):
    @abstractmethod
    async def get_by_id(self, issue_id: UUID) -> Issue | None: ...

    @abstractmethod
    async def create(self, issue: Issue) -> Issue: ...

    @abstractmethod
    async def update(self, issue: Issue) -> Issue: ...

    @abstractmethod
    async def list_by_project(
        self,
        project_id: UUID,
        *,
        status: str | None = None,
        assignee_id: UUID | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> list[Issue]: ...

    @abstractmethod
    async def count_by_project(self, project_id: UUID) -> int: ...
