"""AI feature orchestration using modular prompts and pluggable LLM providers."""

import json
import logging
import re
from typing import TypeVar

from pydantic import BaseModel
from pydantic import ValidationError as PydanticValidationError

from app.core.config import get_settings
from app.core.exceptions import AIServiceError, ValidationError
from app.llm.base import LLMProvider, LLMRequest
from app.llm.prompts.registry import get_prompt
from app.schemas.ai import (
    AIFeatureMeta,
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

logger = logging.getLogger(__name__)
settings = get_settings()

T = TypeVar("T", bound=BaseModel)


class AIService:
    def __init__(self, provider: LLMProvider) -> None:
        self._provider = provider

    async def generate_task_description(
        self, data: GenerateTaskDescriptionRequest
    ) -> GenerateTaskDescriptionResponse:
        result = await self._run_feature(
            "task_description",
            title=data.title,
            task_type=data.task_type,
            project_context=data.project_context or "General software project",
        )
        return GenerateTaskDescriptionResponse(**result)

    async def summarize_comments(
        self, data: SummarizeCommentsRequest
    ) -> SummarizeCommentsResponse:
        result = await self._run_feature(
            "comment_summary",
            task_title=data.task_title,
            comments=data.comments,
        )
        return SummarizeCommentsResponse(**result)

    async def analyze_bug(self, data: AnalyzeBugRequest) -> AnalyzeBugResponse:
        result = await self._run_feature(
            "bug_analysis",
            title=data.title,
            description=data.description or "Not provided",
            steps_to_reproduce=data.steps_to_reproduce or "Not provided",
            environment=data.environment or "Not specified",
        )
        return AnalyzeBugResponse(**result)

    async def suggest_priority(self, data: SuggestPriorityRequest) -> SuggestPriorityResponse:
        result = await self._run_feature(
            "priority_suggestion",
            title=data.title,
            description=data.description or "Not provided",
            task_type=data.task_type,
            project_context=data.project_context or "General software project",
        )
        return SuggestPriorityResponse(**result)

    async def estimate_complexity(
        self, data: EstimateComplexityRequest
    ) -> EstimateComplexityResponse:
        result = await self._run_feature(
            "complexity_estimation",
            title=data.title,
            description=data.description or "Not provided",
            task_type=data.task_type,
            dependencies=data.dependencies,
        )
        return EstimateComplexityResponse(**result)

    async def _run_feature(self, feature: str, **prompt_kwargs: str) -> dict:
        if not await self._provider.is_available():
            raise AIServiceError(
                "AI is not configured. Set AI_ENABLED=true and GEMINI_API_KEY."
            )

        template = get_prompt(feature)
        system_prompt, user_prompt = template.render(**prompt_kwargs)

        response = await self._provider.generate(
            LLMRequest(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                temperature=0.3,
                json_mode=True,
                max_tokens=settings.ai_max_output_tokens,
            )
        )

        parsed = self._parse_json(response.content)
        parsed["meta"] = AIFeatureMeta(
            provider=response.provider,
            model=response.model,
            prompt_version=template.version,
        )
        return parsed

    @staticmethod
    def _parse_json(content: str) -> dict:
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            pass

        match = re.search(r"\{.*\}", content, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass

        logger.error("Failed to parse AI JSON response: %s", content[:500])
        raise ValidationError("AI returned an invalid response format")

    @staticmethod
    def validate_response(model: type[T], data: dict) -> T:
        try:
            return model.model_validate(data)
        except PydanticValidationError as exc:
            raise ValidationError(f"AI response validation failed: {exc}") from exc
