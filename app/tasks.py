from crewai import Task

from app.agents import researcher
from app.debugger import debugger
from app.reviewer import reviewer


# 1. Research Task
research_task = Task(
    description=(
        "Investigate the following reported bug in the Java backend:\n"
        "{bug_report}\n\n"
        "Explore the repository using MCP tools. "
        "Identify relevant files, classes, methods, and execution flow. "
        "Provide exact file paths and line numbers where possible. "
        "Do not assume the root cause yet."
    ),
    expected_output=(
        "A repository investigation report containing relevant files, "
        "classes, methods, execution flow, and code evidence."
    ),
    agent=researcher
)


# 2. Debugging Task
debugging_task = Task(
    description=(
        "Analyze the bug report:\n"
        "{bug_report}\n\n"
        "Use the Researcher's investigation report as context. "
        "Inspect relevant source code using MCP tools. "
        "Identify the root cause and explain why the bug occurs. "
        "Propose the smallest safe Java code change. "
        "Do not modify any files."
    ),
    expected_output=(
        "A debugging report containing the root cause, "
        "supporting code evidence, proposed code changes, "
        "and potential regression risks."
    ),
    agent=debugger,
    context=[research_task]
)


# 3. Review Task
review_task = Task(
    description=(
        "Review the Debugger's proposed solution for this bug:\n"
        "{bug_report}\n\n"
        "Independently inspect relevant code using MCP tools. "
        "Check whether the proposed fix addresses the root cause, "
        "introduces regressions, or misses edge cases. "
        "Do not modify any files."
    ),
    expected_output=(
        "A code review report containing an APPROVED or REJECTED decision, "
        "reasoning, identified risks, missing test cases, "
        "and recommendations."
    ),
    agent=reviewer,
    context=[research_task, debugging_task]
)