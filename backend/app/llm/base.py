"""Core types for LLM provider abstraction."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass(frozen=True)
class LLMMessage:
    role: str
    content: str


@dataclass(frozen=True)
class LLMRequest:
    system_prompt: str
    user_prompt: str
    temperature: float = 0.3
    json_mode: bool = True
    max_tokens: int = 1024


@dataclass(frozen=True)
class LLMResponse:
    content: str
    model: str
    provider: str
    raw: dict = field(default_factory=dict, compare=False)


class LLMProvider(ABC):
    """Provider interface — implement for Gemini, OpenAI, Anthropic, etc."""

    @property
    @abstractmethod
    def name(self) -> str: ...

    @abstractmethod
    async def generate(self, request: LLMRequest) -> LLMResponse: ...

    @abstractmethod
    async def is_available(self) -> bool: ...
