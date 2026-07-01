"""Estimate task complexity in story points."""

from app.llm.prompts.base import PromptTemplate

TEMPLATE = PromptTemplate(
    feature="complexity_estimation",
    system=(
        "You are an agile coach estimating story complexity using Fibonacci story points "
        "(1, 2, 3, 5, 8, 13, 21). Consider scope, unknowns, and dependencies. "
        "Respond ONLY with valid JSON."
    ),
    user_template=(
        "Estimate complexity for this task:\n\n"
        "Title: {title}\n"
        "Description: {description}\n"
        "Task type: {task_type}\n"
        "Dependencies: {dependencies}\n\n"
        "Return JSON:\n"
        '{{"story_points": <fibonacci number>, '
        '"complexity": "<trivial|low|medium|high|very_high>", '
        '"reasoning": "<brief explanation>", '
        '"risks": ["<risk>"]}}'
    ),
)
