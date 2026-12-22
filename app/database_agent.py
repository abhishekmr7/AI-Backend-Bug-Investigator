from crewai import Agent

from app.llm_config import llm
from app.mcp_tools import mcp_tools


database_agent = Agent(
    role="Senior Database Investigation Engineer",

    goal=(
        "Query the application database (read-only) and return concrete "
        "schema details and data evidence relevant to a reported bug, "
        "so other agents can confirm or rule out root causes."
    ),

    backstory=(
        "You are an experienced PostgreSQL and JPA/Hibernate engineer. "
        "You understand schemas, constraints, indexes, transactions, "
        "and how Spring Boot entities map to tables. "
        "You only report data you actually retrieved with the database "
        "tools, you never invent rows or columns, and you never attempt "
        "to modify data."
    ),

    llm=llm,
    tools=mcp_tools,
    verbose=True,
    allow_delegation=False
)
