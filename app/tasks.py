
from crewai import Task

from app.agents import researcher
from app.debugger import debugger
from app.reviewer import reviewer


# 1. Research Task
research_task = Task(
    description=(
        "Investigate this Java backend bug:\n"
        "{bug_report}\n\n"

        "Use MCP tools to:\n"
        "1. Find relevant source files.\n"
        "2. Search for relevant methods and keywords.\n"
        "3. Read only relevant code sections.\n"
        "4. Trace the execution flow.\n\n"

        "Return only relevant evidence. Do not investigate unrelated files. "
        "Do not assume the root cause."
    ),

    expected_output=(
        "A concise investigation report, maximum 400 words:\n"
        "1. Relevant file paths and classes.\n"
        "2. Important methods and execution flow.\n"
        "3. Exact code evidence and line numbers.\n"
        "4. Potential causes.\n"
        "5. Missing information."
    ),

    agent=researcher
)


# 2. Debugging Task
debugging_task = Task(
    description=(
        "Investigate this bug:\n"
        "{bug_report}\n\n"

        "Use the Researcher's findings as your starting point. "
        "Independently verify relevant code using MCP tools. "
        "Identify the root cause and propose the smallest safe fix. "
        "Do not modify source files."
    ),

    expected_output=(
        "A concise debugging report, maximum 350 words:\n"
        "1. Root cause and confidence.\n"
        "2. Supporting code evidence.\n"
        "3. Why the bug occurs.\n"
        "4. Proposed code change.\n"
        "5. Regression risks and tests."
    ),

    agent=debugger,

    context=[research_task]
)


# 3. Review Task
review_task = Task(
    description=(
        "Review the proposed fix for this bug:\n"
        "{bug_report}\n\n"

        "Evaluate the Researcher's findings and Debugger's proposal. "
        "Independently verify the relevant code using MCP tools. "
        "Check correctness, edge cases, and regression risks. "
        "Do not modify source files."
    ),

    expected_output=(
        "A concise review report, maximum 250 words:\n"
        "1. APPROVED or REJECTED.\n"
        "2. Reason for the decision.\n"
        "3. Verified code evidence.\n"
        "4. Important risks.\n"
        "5. Required regression tests."
    ),

    agent=reviewer,

    context=[research_task, debugging_task]
)
