
from crewai import Crew, Process

from app.agents import researcher
from app.debugger import debugger
from app.coder import coder
from app.database_agent import database_agent
from app.reviewer import reviewer

from app.tasks import (
    research_task,
    database_task,
    debugging_task,
    coding_task,
    review_task
)

from app.mcp_tools import mcp_adapter


bug_investigation_crew = Crew(
    agents=[
        researcher,
        database_agent,
        debugger,
        coder,
        reviewer
    ],

    tasks=[
        research_task,
        database_task,
        debugging_task,
        coding_task,
        review_task
    ],

    process=Process.sequential,

    verbose=True
)


def print_task_report(title, task):

    print(f"\n========== {title} ==========")

    if task.output:
        print(task.output.raw)
    else:
        print("No task output available.")


def investigate_bug(bug_report: str):

    try:
        result = bug_investigation_crew.kickoff(
            inputs={
                "bug_report": bug_report
            }
        )

        print_task_report("RESEARCH REPORT", research_task)

        print_task_report("DATABASE REPORT", database_task)

        print_task_report("DEBUGGING REPORT", debugging_task)

        print_task_report("SUGGESTED CODE FIX", coding_task)

        print_task_report("CODE REVIEW REPORT", review_task)

        print("\n========== TOKEN USAGE ==========")

        if hasattr(bug_investigation_crew, "usage_metrics"):
            print(bug_investigation_crew.usage_metrics)

        return result

    finally:
        mcp_adapter.stop()
