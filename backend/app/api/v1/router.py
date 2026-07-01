"""API v1 router aggregation."""

from fastapi import APIRouter

from app.api.v1 import (
    activity,
    ai,
    attachments,
    auth,
    comments,
    health,
    notifications,
    organizations,
    projects,
    tasks,
    users,
)

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(organizations.router)
api_router.include_router(projects.router)
api_router.include_router(tasks.router)
api_router.include_router(comments.router)
api_router.include_router(attachments.router)
api_router.include_router(notifications.router)
api_router.include_router(activity.router)
api_router.include_router(ai.router)
