from crewai import Crew, Process

from app.agents import researcher
from app.debugger import debugger
from app.reviewer import reviewer

from app.tasks import (
    research_task,
    debugging_task,
    review_task
)

from app.mcp_tools import mcp_adapter


# Create the investigation crew
bug_investigation_crew = Crew(

    agents=[
        researcher,
        debugger,
        reviewer
    ],

    tasks=[
        research_task,
        debugging_task,
        review_task
    ],

    process=Process.sequential,

    verbose=True
)


def investigate_bug(bug_report: str):

    try:
        result = bug_investigation_crew.kickoff(
            inputs={
                "bug_report": bug_report
            }
        )

        return result

    finally:
        mcp_adapter.stop()