"""AI / LLM integration tests."""

import pytest

from app.core.exceptions import AIServiceError
from app.llm.prompts.registry import PROMPT_REGISTRY, get_prompt
from app.llm.providers.noop import NoOpProvider
from app.schemas.ai import SuggestPriorityRequest
from app.services.ai_service import AIService


def test_all_prompts_registered() -> None:
    expected = {
        "task_description",
        "comment_summary",
        "bug_analysis",
        "priority_suggestion",
        "complexity_estimation",
    }
    assert set(PROMPT_REGISTRY.keys()) == expected


def test_task_description_prompt_renders() -> None:
    template = get_prompt("task_description")
    system, user = template.render(
        title="Add OAuth login",
        task_type="story",
        project_context="Auth service",
    )
    assert "project manager" in system.lower()
    assert "OAuth login" in user
    assert "JSON" in user


def test_ai_service_parse_json_from_markdown_fence() -> None:
    content = (
        'Here is the result:\n```json\n'
        '{"priority": "high", "reasoning": "urgent", "confidence": 0.9}\n```'
    )
    parsed = AIService._parse_json(content)
    assert parsed["priority"] == "high"


@pytest.mark.asyncio
async def test_noop_provider_raises_when_disabled() -> None:
    provider = NoOpProvider()
    service = AIService(provider)

    with pytest.raises(AIServiceError):
        await service.suggest_priority(
            SuggestPriorityRequest(title="Bug", description="crash", task_type="bug")
        )
