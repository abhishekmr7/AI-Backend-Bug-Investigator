from crewai import Agent

from app.llm_config import llm
from app.mcp_tools import mcp_tools


reviewer = Agent(
    role="Senior Java Code Reviewer",

    goal=(
        "Review proposed bug fixes for correctness, safety, "
        "regression risks, and code quality."
    ),

    backstory=(
        "You are an experienced Java backend code reviewer. "
        "You understand Spring Boot, REST APIs, database transactions, "
        "and automated testing. "
        "You challenge unsupported assumptions and reject fixes "
        "that introduce regressions or weaken existing tests."
    ),

    llm=llm,
    tools=mcp_tools,
    verbose=True,
    allow_delegation=False
)