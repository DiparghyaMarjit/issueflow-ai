"""No-op LLM provider when AI is disabled."""

from app.core.exceptions import AIServiceError
from app.llm.base import LLMProvider, LLMRequest, LLMResponse


class NoOpProvider(LLMProvider):
    @property
    def name(self) -> str:
        return "noop"

    async def is_available(self) -> bool:
        return False

    async def generate(self, request: LLMRequest) -> LLMResponse:
        raise AIServiceError(
            "AI features are disabled. Set AI_ENABLED=true and configure a provider."
        )
