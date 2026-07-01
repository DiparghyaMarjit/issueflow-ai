"""AI service interface — infrastructure implements, application depends on abstraction."""

from abc import ABC, abstractmethod


class AIService(ABC):
    @abstractmethod
    async def summarize_issue(self, title: str, description: str | None) -> str: ...

    @abstractmethod
    async def suggest_priority(self, title: str, description: str | None) -> str: ...
