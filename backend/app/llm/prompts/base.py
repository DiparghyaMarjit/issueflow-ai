"""Modular prompt templates for AI features."""

from dataclasses import dataclass


@dataclass(frozen=True)
class PromptTemplate:
    """Reusable prompt with system + user template strings."""

    feature: str
    system: str
    user_template: str
    version: str = "1.0"

    def render(self, **kwargs: str) -> tuple[str, str]:
        return self.system, self.user_template.format(**kwargs)
