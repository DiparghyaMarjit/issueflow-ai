"""Google Gemini LLM provider."""

import logging

import httpx

from app.core.config import get_settings
from app.core.exceptions import AIServiceError
from app.llm.base import LLMProvider, LLMRequest, LLMResponse

logger = logging.getLogger(__name__)
settings = get_settings()

GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta"


class GeminiProvider(LLMProvider):
    """Async Gemini integration via REST API."""

    def __init__(
        self,
        api_key: str,
        model: str,
        timeout: float = 30.0,
        max_output_tokens: int = 1024,
    ) -> None:
        self._api_key = api_key
        self._model = model
        self._timeout = timeout
        self._max_output_tokens = max_output_tokens
        self._client = httpx.AsyncClient(timeout=timeout)

    @property
    def name(self) -> str:
        return "gemini"

    async def is_available(self) -> bool:
        return bool(self._api_key)

    async def generate(self, request: LLMRequest) -> LLMResponse:
        if not self._api_key:
            raise AIServiceError("Gemini API key is not configured")

        url = f"{GEMINI_API_BASE}/models/{self._model}:generateContent"

        payload: dict = {
            "contents": [{"role": "user", "parts": [{"text": request.user_prompt}]}],
            "systemInstruction": {"parts": [{"text": request.system_prompt}]},
            "generationConfig": {
                "temperature": request.temperature,
                "maxOutputTokens": request.max_tokens or self._max_output_tokens,
            },
        }

        if request.json_mode:
            payload["generationConfig"]["responseMimeType"] = "application/json"

        try:
            response = await self._client.post(
                url,
                params={"key": self._api_key},
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
        except httpx.HTTPStatusError as exc:
            logger.exception("Gemini API HTTP error: %s", exc.response.text)
            raise AIServiceError("AI provider returned an error") from exc
        except httpx.RequestError as exc:
            logger.exception("Gemini API request failed")
            raise AIServiceError("AI provider is unreachable") from exc

        content = self._extract_text(data)
        if not content:
            raise AIServiceError("AI provider returned an empty response")

        return LLMResponse(
            content=content,
            model=self._model,
            provider=self.name,
            raw=data,
        )

    @staticmethod
    def _extract_text(data: dict) -> str:
        candidates = data.get("candidates", [])
        if not candidates:
            return ""
        parts = candidates[0].get("content", {}).get("parts", [])
        return "".join(part.get("text", "") for part in parts).strip()

    async def close(self) -> None:
        await self._client.aclose()
