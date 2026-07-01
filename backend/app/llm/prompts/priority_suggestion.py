"""Suggest task priority based on context."""

from app.llm.prompts.base import PromptTemplate

TEMPLATE = PromptTemplate(
    feature="priority_suggestion",
    system=(
        "You are a product manager prioritizing engineering work. "
        "Suggest task priority based on impact, urgency, and risk. "
        "Valid priorities: lowest, low, medium, high, highest. "
        "Respond ONLY with valid JSON."
    ),
    user_template=(
        "Suggest priority for this task:\n\n"
        "Title: {title}\n"
        "Description: {description}\n"
        "Task type: {task_type}\n"
        "Project context: {project_context}\n\n"
        "Return JSON:\n"
        '{{"priority": "<lowest|low|medium|high|highest>", '
        '"reasoning": "<1-2 sentences>", '
        '"confidence": <0.0-1.0>}}'
    ),
)
