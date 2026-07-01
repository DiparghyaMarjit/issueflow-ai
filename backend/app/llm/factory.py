"""LLM provider factory — selects provider from configuration."""

from functools import lru_cache

from app.core.config import get_settings
from app.llm.base import LLMProvider
from app.llm.providers.gemini import GeminiProvider
from app.llm.providers.noop import NoOpProvider

settings = get_settings()


@lru_cache
def get_llm_provider() -> LLMProvider:
    if not settings.ai_enabled:
        return NoOpProvider()

    if settings.ai_provider == "gemini":
        return GeminiProvider(
            api_key=settings.gemini_api_key,
            model=settings.gemini_model,
            timeout=float(settings.ai_request_timeout_seconds),
            max_output_tokens=settings.ai_max_output_tokens,
        )

    # Future: elif settings.ai_provider == "openai": return OpenAIProvider(...)

    return NoOpProvider()
