"""SQLAlchemy ORM models — persistence only, mapped to domain entities."""

from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.entities.models import Issue as IssueEntity
from app.domain.entities.models import Project as ProjectEntity
from app.domain.entities.models import User as UserEntity
from app.domain.entities.models import Workspace as WorkspaceEntity
from app.domain.value_objects.enums import (
    IssuePriority,
    IssueStatus,
    IssueType,
    ProjectRole,
)
from app.infrastructure.persistence.database import Base


def _utcnow() -> datetime:
    return datetime.now(UTC)


class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(200), nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

    def to_entity(self) -> UserEntity:
        return UserEntity(
            id=self.id,
            email=self.email,
            full_name=self.full_name,
            hashed_password=self.hashed_password,
            is_active=self.is_active,
            created_at=self.created_at,
            updated_at=self.updated_at,
        )

    @classmethod
    def from_entity(cls, entity: UserEntity) -> "UserModel":
        return cls(
            id=entity.id,
            email=entity.email,
            full_name=entity.full_name,
            hashed_password=entity.hashed_password,
            is_active=entity.is_active,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )


class WorkspaceModel(Base):
    __tablename__ = "workspaces"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    slug: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    owner_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

    projects: Mapped[list["ProjectModel"]] = relationship(back_populates="workspace")

    def to_entity(self) -> WorkspaceEntity:
        return WorkspaceEntity(
            id=self.id,
            name=self.name,
            slug=self.slug,
            owner_id=self.owner_id,
            description=self.description,
            created_at=self.created_at,
            updated_at=self.updated_at,
        )


class ProjectModel(Base):
    __tablename__ = "projects"
    __table_args__ = (UniqueConstraint("workspace_id", "key", name="uq_workspace_project_key"),)

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    workspace_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    key: Mapped[str] = mapped_column(String(10), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

    workspace: Mapped["WorkspaceModel"] = relationship(back_populates="projects")
    issues: Mapped[list["IssueModel"]] = relationship(back_populates="project")

    def to_entity(self) -> ProjectEntity:
        return ProjectEntity(
            id=self.id,
            workspace_id=self.workspace_id,
            name=self.name,
            key=self.key,
            description=self.description,
            created_at=self.created_at,
            updated_at=self.updated_at,
        )


class ProjectMemberModel(Base):
    __tablename__ = "project_members"
    __table_args__ = (UniqueConstraint("project_id", "user_id", name="uq_project_member"),)

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("projects.id"), nullable=False
    )
    user_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    role: Mapped[str] = mapped_column(String(20), default=ProjectRole.MEMBER.value)
    joined_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class IssueModel(Base):
    __tablename__ = "issues"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("projects.id"), nullable=False, index=True
    )
    reporter_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    assignee_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id"), nullable=True, index=True
    )
    parent_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("issues.id"), nullable=True
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    issue_type: Mapped[str] = mapped_column(String(20), default=IssueType.TASK.value)
    status: Mapped[str] = mapped_column(String(20), default=IssueStatus.BACKLOG.value, index=True)
    priority: Mapped[str] = mapped_column(String(20), default=IssuePriority.MEDIUM.value)
    story_points: Mapped[int | None] = mapped_column(Integer, nullable=True)
    ai_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

    project: Mapped["ProjectModel"] = relationship(back_populates="issues")

    def to_entity(self) -> IssueEntity:
        return IssueEntity(
            id=self.id,
            project_id=self.project_id,
            reporter_id=self.reporter_id,
            assignee_id=self.assignee_id,
            parent_id=self.parent_id,
            title=self.title,
            description=self.description,
            issue_type=IssueType(self.issue_type),
            status=IssueStatus(self.status),
            priority=IssuePriority(self.priority),
            story_points=self.story_points,
            ai_summary=self.ai_summary,
            created_at=self.created_at,
            updated_at=self.updated_at,
        )

    @classmethod
    def from_entity(cls, entity: IssueEntity) -> "IssueModel":
        return cls(
            id=entity.id,
            project_id=entity.project_id,
            reporter_id=entity.reporter_id,
            assignee_id=entity.assignee_id,
            parent_id=entity.parent_id,
            title=entity.title,
            description=entity.description,
            issue_type=entity.issue_type.value,
            status=entity.status.value,
            priority=entity.priority.value,
            story_points=entity.story_points,
            ai_summary=entity.ai_summary,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
