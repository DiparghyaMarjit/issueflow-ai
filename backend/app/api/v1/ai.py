"""AI-powered feature endpoints."""

from fastapi import APIRouter, status

from app.api.deps import AIServiceDep, CurrentUser
from app.schemas.ai import (
    AnalyzeBugRequest,
    AnalyzeBugResponse,
    EstimateComplexityRequest,
    EstimateComplexityResponse,
    GenerateTaskDescriptionRequest,
    GenerateTaskDescriptionResponse,
    SuggestPriorityRequest,
    SuggestPriorityResponse,
    SummarizeCommentsRequest,
    SummarizeCommentsResponse,
)

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post(
    "/tasks/generate-description",
    response_model=GenerateTaskDescriptionResponse,
    status_code=status.HTTP_200_OK,
)
async def generate_task_description(
    data: GenerateTaskDescriptionRequest,
    _user: CurrentUser,
    service: AIServiceDep,
) -> GenerateTaskDescriptionResponse:
    return await service.generate_task_description(data)


@router.post(
    "/comments/summarize",
    response_model=SummarizeCommentsResponse,
)
async def summarize_comments(
    data: SummarizeCommentsRequest,
    _user: CurrentUser,
    service: AIServiceDep,
) -> SummarizeCommentsResponse:
    return await service.summarize_comments(data)


@router.post(
    "/bugs/analyze",
    response_model=AnalyzeBugResponse,
)
async def analyze_bug(
    data: AnalyzeBugRequest,
    _user: CurrentUser,
    service: AIServiceDep,
) -> AnalyzeBugResponse:
    return await service.analyze_bug(data)


@router.post(
    "/tasks/suggest-priority",
    response_model=SuggestPriorityResponse,
)
async def suggest_priority(
    data: SuggestPriorityRequest,
    _user: CurrentUser,
    service: AIServiceDep,
) -> SuggestPriorityResponse:
    return await service.suggest_priority(data)


@router.post(
    "/tasks/estimate-complexity",
    response_model=EstimateComplexityResponse,
)
async def estimate_complexity(
    data: EstimateComplexityRequest,
    _user: CurrentUser,
    service: AIServiceDep,
) -> EstimateComplexityResponse:
    return await service.estimate_complexity(data)
