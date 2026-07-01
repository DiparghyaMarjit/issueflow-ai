"""Mock LLM provider for testing."""

import json

from app.llm.base import LLMProvider, LLMRequest, LLMResponse


class MockLLMProvider(LLMProvider):
    """Returns deterministic JSON responses based on prompt feature keywords."""

    @property
    def name(self) -> str:
        return "mock"

    async def is_available(self) -> bool:
        return True

    async def generate(self, request: LLMRequest) -> LLMResponse:
        user = request.user_prompt.lower()
        payload: dict

        if "bug" in user or "analyze this bug" in user:
            payload = {
                "severity": "high",
                "root_cause_hypothesis": "Null pointer in auth handler",
                "reproduction_steps": ["Open login page", "Submit empty form"],
                "suggested_fix": "Add input validation",
                "affected_areas": ["auth"],
            }
        elif "summarize" in user or "comment thread" in user:
            payload = {
                "summary": "Team agreed to fix the bug in sprint 2.",
                "key_decisions": ["Defer to next sprint"],
                "open_questions": ["Need QA sign-off?"],
            }
        elif "priority" in user:
            payload = {
                "priority": "high",
                "reasoning": "Blocks user login flow",
                "confidence": 0.85,
            }
        elif "complexity" in user or "estimate" in user or "fibonacci" in user:
            payload = {
                "story_points": 5,
                "complexity": "medium",
                "reasoning": "Moderate scope with one dependency",
                "risks": ["Third-party API changes"],
            }
        else:
            payload = {
                "description": "Implement the feature with tests and documentation.",
                "acceptance_criteria": [
                    "Feature works as specified",
                    "Unit tests pass",
                ],
            }

        return LLMResponse(
            content=json.dumps(payload),
            model="mock-model",
            provider=self.name,
        )
