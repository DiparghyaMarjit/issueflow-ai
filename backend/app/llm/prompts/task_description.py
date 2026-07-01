"""Generate structured task descriptions from a title."""

from app.llm.prompts.base import PromptTemplate

TEMPLATE = PromptTemplate(
    feature="task_description",
    system=(
        "You are a senior technical project manager. "
        "Write clear, actionable task descriptions for software teams. "
        "Respond ONLY with valid JSON matching the requested schema."
    ),
    user_template=(
        "Generate a task description for the following:\n\n"
        "Title: {title}\n"
        "Task type: {task_type}\n"
        "Project context: {project_context}\n\n"
        "Return JSON:\n"
        '{{"description": "<markdown description with acceptance criteria>", '
        '"acceptance_criteria": ["<criterion 1>", "<criterion 2>"]}}'
    ),
)
