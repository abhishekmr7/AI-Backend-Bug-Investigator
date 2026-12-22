
from crewai import Task

from app.agents import researcher
from app.debugger import debugger
from app.coder import coder
from app.database_agent import database_agent
from app.reviewer import reviewer


# 1. Research Task
research_task = Task(
    description=(
        "Investigate this Java backend bug:\n"
        "{bug_report}\n\n"

        "Investigation instructions:\n"
        "1. Identify the likely microservice from the bug report.\n"
        "2. Use list_repository_files with a relevant path_filter.\n"
        "3. Search relevant methods and keywords using "
        "search_repository_code with a path_filter.\n"
        "4. Read only relevant code sections.\n"
        "5. Trace the execution flow from controller to service, "
        "repository, and database where relevant.\n"
        "6. Expand into common modules only when evidence requires it.\n\n"

        "Return relevant repository evidence only. "
        "Do not assume the reported behaviour is necessarily a bug. "
        "Do not invent missing implementation details."
    ),

    expected_output=(
        "A concise investigation report, maximum 400 words:\n"
        "1. Relevant file paths and classes.\n"
        "2. Important methods and execution flow.\n"
        "3. Exact code evidence and line numbers.\n"
        "4. Potential causes supported by evidence.\n"
        "5. Missing information and unverified assumptions."
    ),

    agent=researcher
)


# 2. Database Task
database_task = Task(
    description=(
        "Gather database evidence for this Java backend bug:\n"
        "{bug_report}\n\n"

        "Use the Researcher's findings to learn which entities, tables "
        "and columns are involved.\n"
        "1. Use list_database_tables to find the relevant tables.\n"
        "2. Use describe_database_table to inspect columns, constraints, "
        "foreign keys and indexes.\n"
        "3. Use query_database (SELECT only, add WHERE and LIMIT) or "
        "sample_database_rows to check actual data related to the bug.\n"
        "4. Compare the schema and data with the code's expectations.\n\n"

        "Never modify data. Avoid SELECT * on large tables and do not "
        "repeat sensitive values unnecessarily. If the database is "
        "unreachable, report that instead of guessing."
    ),

    expected_output=(
        "A concise database report, maximum 300 words:\n"
        "1. Relevant tables and columns.\n"
        "2. Constraints, keys and indexes that matter.\n"
        "3. Queries executed and the exact data returned (summarised).\n"
        "4. Mismatches between data/schema and the code's assumptions.\n"
        "5. Missing information or unverified assumptions."
    ),

    agent=database_agent,

    context=[research_task]
)


# 3. Debugging Task
debugging_task = Task(
    description=(
        "Investigate this reported Java backend bug:\n"
        "{bug_report}\n\n"

        "Use the Researcher's findings as your starting point. "
        "Independently verify relevant code using MCP tools.\n\n"

        "Determine whether the reported behaviour is genuinely "
        "a defect or possibly intended business behaviour. "
        "Identify the root cause only when supported by evidence. "
        "Propose the smallest safe fix if a defect is confirmed. "
        "Do not modify source files."
    ),

    expected_output=(
        "A concise debugging report, maximum 350 words:\n"
        "1. Bug confirmed, not confirmed, or insufficient evidence.\n"
        "2. Root cause and confidence, if confirmed.\n"
        "3. Supporting code evidence.\n"
        "4. Why the behaviour occurs.\n"
        "5. Proposed code change, if applicable.\n"
        "6. Regression risks and recommended tests."
    ),

    agent=debugger,

    context=[research_task, database_task]
)


# 4. Coding Task
coding_task = Task(
    description=(
        "Suggest the code fix for this Java backend bug:\n"
        "{bug_report}\n\n"

        "Use the Researcher, Database and Debugger reports as context. "
        "If the Debugger did not confirm a defect, do not invent a fix: "
        "say so and stop.\n\n"

        "1. Re-read the exact code to change with read_repository_file, "
        "so line numbers and context are accurate.\n"
        "2. Make the smallest safe change that addresses the root cause, "
        "following existing code style and conventions.\n"
        "3. If the fix needs a schema or data change, provide it as a "
        "separate SQL migration suggestion; never run it.\n"
        "4. Suggest unit/integration tests covering the bug and edge cases.\n\n"

        "Do not modify any files. Only reference classes and methods you "
        "have verified exist in the repository."
    ),

    expected_output=(
        "A concise fix proposal, maximum 400 words plus code:\n"
        "1. One-sentence summary of the fix.\n"
        "2. Unified diff (```diff) per changed file with file paths.\n"
        "3. Suggested tests (Java code).\n"
        "4. Optional SQL migration, if required.\n"
        "5. Risks and assumptions."
    ),

    agent=coder,

    # Human approval gate: after the coder answers, the console shows the
    # proposal and asks for feedback. Press Enter to approve; type feedback
    # to make the coder revise the fix before the review step.
    human_input=True,

    context=[research_task, database_task, debugging_task]
)


# 5. Review Task
review_task = Task(
    description=(
        "Review the investigation and proposed fix for this bug:\n"
        "{bug_report}\n\n"

        "Evaluate the Researcher's findings, Debugger's proposal and "
        "the Coder's suggested code and tests. "
        "Independently verify relevant code using MCP tools.\n\n"

        "Check whether the reported behaviour is actually a defect, "
        "whether the root cause follows from the evidence, and whether "
        "the proposed fix is safe. Do not modify source files."
    ),

    expected_output=(
        "A concise review report, maximum 250 words:\n"
        "1. APPROVED or REJECTED.\n"
        "2. Whether the bug is confirmed.\n"
        "3. Reason for the decision.\n"
        "4. Verified code evidence.\n"
        "5. Important risks.\n"
        "6. Required regression tests."
    ),

    agent=reviewer,

    context=[research_task, database_task, debugging_task, coding_task]
)
