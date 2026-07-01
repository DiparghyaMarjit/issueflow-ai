"""Summarize task comment threads."""

from app.llm.prompts.base import PromptTemplate

TEMPLATE = PromptTemplate(
    feature="comment_summary",
    system=(
        "You are an expert at synthesizing technical discussions. "
        "Summarize comment threads concisely, highlighting decisions and open questions. "
        "Respond ONLY with valid JSON."
    ),
    user_template=(
        "Summarize this comment thread for task: {task_title}\n\n"
        "Comments:\n{comments}\n\n"
        "Return JSON:\n"
        '{{"summary": "<2-4 sentence summary>", '
        '"key_decisions": ["<decision>"], '
        '"open_questions": ["<question>"]}}'
    ),
)
