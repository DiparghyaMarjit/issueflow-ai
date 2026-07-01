"""FastAPI dependency injection wiring."""

from typing import Annotated
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.use_cases.auth import AuthUseCase
from app.application.use_cases.issue import IssueUseCase
from app.application.use_cases.project import ProjectUseCase
from app.application.use_cases.workspace import WorkspaceUseCase
from app.domain.exceptions import AuthenticationError
from app.infrastructure.ai.openai_service import build_ai_service
from app.infrastructure.persistence.database import get_db_session
from app.infrastructure.persistence.repositories import (
    SQLAlchemyIssueRepository,
    SQLAlchemyProjectRepository,
    SQLAlchemyUserRepository,
    SQLAlchemyWorkspaceRepository,
)
from app.infrastructure.security.jwt import decode_token

security_scheme = HTTPBearer(auto_error=False)

DbSession = Annotated[AsyncSession, Depends(get_db_session)]
Credentials = Annotated[HTTPAuthorizationCredentials | None, Depends(security_scheme)]


async def get_auth_use_case(session: DbSession) -> AuthUseCase:
    return AuthUseCase(SQLAlchemyUserRepository(session))


async def get_workspace_use_case(session: DbSession) -> WorkspaceUseCase:
    return WorkspaceUseCase(SQLAlchemyWorkspaceRepository(session))


async def get_project_use_case(session: DbSession) -> ProjectUseCase:
    return ProjectUseCase(
        SQLAlchemyProjectRepository(session),
        SQLAlchemyWorkspaceRepository(session),
    )


async def get_issue_use_case(session: DbSession) -> IssueUseCase:
    return IssueUseCase(
        SQLAlchemyIssueRepository(session),
        SQLAlchemyProjectRepository(session),
        build_ai_service(),
    )


async def get_current_user_id(credentials: Credentials) -> UUID:
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        return decode_token(credentials.credentials, expected_type="access")
    except AuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=exc.message,
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


CurrentUserId = Annotated[UUID, Depends(get_current_user_id)]

AuthUseCaseDep = Annotated[AuthUseCase, Depends(get_auth_use_case)]
WorkspaceUseCaseDep = Annotated[WorkspaceUseCase, Depends(get_workspace_use_case)]
ProjectUseCaseDep = Annotated[ProjectUseCase, Depends(get_project_use_case)]
IssueUseCaseDep = Annotated[IssueUseCase, Depends(get_issue_use_case)]
