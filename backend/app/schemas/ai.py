"""AI feature schemas."""

from pydantic import BaseModel, Field


class AIFeatureMeta(BaseModel):
    provider: str
    model: str
    prompt_version: str


class GenerateTaskDescriptionRequest(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    task_type: str = Field(default="task", max_length=20)
    project_context: str = Field(default="", max_length=2000)


class GenerateTaskDescriptionResponse(BaseModel):
    description: str
    acceptance_criteria: list[str]
    meta: AIFeatureMeta


class SummarizeCommentsRequest(BaseModel):
    task_title: str = Field(min_length=1, max_length=500)
    comments: str = Field(min_length=1, max_length=50000)


class SummarizeCommentsResponse(BaseModel):
    summary: str
    key_decisions: list[str]
    open_questions: list[str]
    meta: AIFeatureMeta


class AnalyzeBugRequest(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    description: str = Field(default="", max_length=10000)
    steps_to_reproduce: str = Field(default="", max_length=5000)
    environment: str = Field(default="", max_length=1000)


class AnalyzeBugResponse(BaseModel):
    severity: str
    root_cause_hypothesis: str
    reproduction_steps: list[str]
    suggested_fix: str
    affected_areas: list[str]
    meta: AIFeatureMeta


class SuggestPriorityRequest(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    description: str = Field(default="", max_length=10000)
    task_type: str = Field(default="task", max_length=20)
    project_context: str = Field(default="", max_length=2000)


class SuggestPriorityResponse(BaseModel):
    priority: str
    reasoning: str
    confidence: float = Field(ge=0.0, le=1.0)
    meta: AIFeatureMeta


class EstimateComplexityRequest(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    description: str = Field(default="", max_length=10000)
    task_type: str = Field(default="task", max_length=20)
    dependencies: str = Field(default="none", max_length=2000)


class EstimateComplexityResponse(BaseModel):
    story_points: int = Field(ge=1, le=21)
    complexity: str
    reasoning: str
    risks: list[str]
    meta: AIFeatureMeta
