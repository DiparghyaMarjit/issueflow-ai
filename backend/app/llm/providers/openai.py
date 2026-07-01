"""OpenAI provider stub — implement when adding OpenAI support.

Follow the same LLMProvider interface as GeminiProvider.
Register in app/llm/factory.py when ready.
"""

from app.core.exceptions import AIServiceError
from app.llm.base import LLMProvider, LLMRequest, LLMResponse


class OpenAIProvider(LLMProvider):
    @property
    def name(self) -> str:
        return "openai"

    async def is_available(self) -> bool:
        return False

    async def generate(self, request: LLMRequest) -> LLMResponse:
        raise AIServiceError("OpenAI provider is not yet implemented")
