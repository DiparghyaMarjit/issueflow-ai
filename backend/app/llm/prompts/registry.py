"""Prompt template registry."""

from app.llm.prompts import (
    bug_analysis,
    comment_summary,
    complexity_estimation,
    priority_suggestion,
    task_description,
)
from app.llm.prompts.base import PromptTemplate

PROMPT_REGISTRY: dict[str, PromptTemplate] = {
    "task_description": task_description.TEMPLATE,
    "comment_summary": comment_summary.TEMPLATE,
    "bug_analysis": bug_analysis.TEMPLATE,
    "priority_suggestion": priority_suggestion.TEMPLATE,
    "complexity_estimation": complexity_estimation.TEMPLATE,
}


def get_prompt(feature: str) -> PromptTemplate:
    if feature not in PROMPT_REGISTRY:
        raise KeyError(f"Unknown prompt feature: {feature}")
    return PROMPT_REGISTRY[feature]
