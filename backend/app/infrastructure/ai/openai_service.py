"""AI service implementations — OpenAI when enabled, no-op fallback otherwise."""

import logging

import httpx

from app.application.interfaces.ai_service import AIService
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class NoOpAIService(AIService):
    """Safe fallback when AI is disabled — returns empty suggestions."""

    async def summarize_issue(self, title: str, description: str | None) -> str:
        return ""

    async def suggest_priority(self, title: str, description: str | None) -> str:
        return "medium"


class OpenAIService(AIService):
    """Production OpenAI integration with timeout and error isolation."""

    def __init__(self, api_key: str, model: str) -> None:
        self._api_key = api_key
        self._model = model
        self._client = httpx.AsyncClient(
            base_url="https://api.openai.com/v1",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=30.0,
        )

    async def _chat(self, system: str, user: str) -> str:
        response = await self._client.post(
            "/chat/completions",
            json={
                "model": self._model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                "temperature": 0.3,
                "max_tokens": 300,
            },
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()

    async def summarize_issue(self, title: str, description: str | None) -> str:
        try:
            content = f"Title: {title}\nDescription: {description or 'N/A'}"
            return await self._chat(
                "Summarize this issue in 1-2 sentences for a project board.",
                content,
            )
        except Exception:
            logger.exception("AI summarization failed")
            return ""

    async def suggest_priority(self, title: str, description: str | None) -> str:
        try:
            content = f"Title: {title}\nDescription: {description or 'N/A'}"
            result = await self._chat(
                "Classify priority as one of: lowest, low, medium, high, highest. "
                "Reply with only the priority word.",
                content,
            )
            return result.lower().strip()
        except Exception:
            logger.exception("AI priority suggestion failed")
            return "medium"


def build_ai_service() -> AIService:
    if settings.ai_enabled and settings.openai_api_key:
        return OpenAIService(settings.openai_api_key, settings.ai_model)
    return NoOpAIService()
