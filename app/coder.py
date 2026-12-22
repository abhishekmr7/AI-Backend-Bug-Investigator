from crewai import Agent

from app.llm_config import llm
from app.mcp_tools import mcp_tools


coder = Agent(
    role="Senior Java Spring Boot Developer",

    goal=(
        "Turn the confirmed root cause of a backend bug into a minimal, "
        "correct, ready-to-apply Java code change, delivered as a "
        "unified diff with tests."
    ),

    backstory=(
        "You are an experienced Java and Spring Boot developer. "
        "You write small, idiomatic fixes that follow the conventions "
        "of the surrounding code, handle null and edge cases, respect "
        "transaction boundaries, and come with JUnit/Mockito tests. "
        "You always read the exact current code with the repository "
        "tools before proposing changes, never invent classes or "
        "methods, and never modify files yourself."
    ),

    llm=llm,
    tools=mcp_tools,
    verbose=True,
    allow_delegation=False
)
