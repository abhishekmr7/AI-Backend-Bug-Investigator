from crewai import Crew, Task

from app.agents import researcher
from app.mcp_tools import mcp_adapter


research_task = Task(
    description=(
        "Search the Java backend repository for code related to "
        "money transfers. Identify relevant service classes, "
        "controllers, and methods. Explain how the transfer flow works. "
        "Use repository tools to support your findings. "
        "Do not invent file names or methods."
    ),
    expected_output=(
        "A report containing relevant file paths, class names, "
        "important methods, and a short explanation of the transfer flow."
    ),
    agent=researcher
)

crew = Crew(
    agents=[researcher],
    tasks=[research_task],
    verbose=True
)

try:
    result = crew.kickoff()

    print("\n===== RESEARCH REPORT =====")
    print(result)

finally:
    mcp_adapter.stop()