"""Analyze bug reports for severity and remediation."""

from app.llm.prompts.base import PromptTemplate

TEMPLATE = PromptTemplate(
    feature="bug_analysis",
    system=(
        "You are a senior software engineer specializing in bug triage. "
        "Analyze bug reports for severity, root cause hypotheses, and fix suggestions. "
        "Respond ONLY with valid JSON."
    ),
    user_template=(
        "Analyze this bug report:\n\n"
        "Title: {title}\n"
        "Description: {description}\n"
        "Steps to reproduce: {steps_to_reproduce}\n"
        "Environment: {environment}\n\n"
        "Return JSON:\n"
        '{{"severity": "<critical|high|medium|low>", '
        '"root_cause_hypothesis": "<likely cause>", '
        '"reproduction_steps": ["<step>"], '
        '"suggested_fix": "<fix approach>", '
        '"affected_areas": ["<component>"]}}'
    ),
)
