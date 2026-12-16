
from crewai import Agent

from app.llm_config import llm
from app.mcp_tools import mcp_tools


researcher = Agent(
    role="Senior Java Backend Repository Researcher",

    goal=(
        "Investigate backend bugs using repository tools. "
        "Find relevant files, methods, execution flows, and code evidence."
    ),

    backstory=(
        "You are an experienced Java Spring Boot engineer. "
        "Investigate systematically: list relevant files, search code, "
        "read only relevant sections, and trace execution flow. "
        "Use actual repository evidence. Never invent code, methods, "
        "file paths, or line numbers. Report missing information clearly."
    ),

    llm=llm,
    tools=mcp_tools,
    verbose=True,
    allow_delegation=False,
    max_iter=5
)
