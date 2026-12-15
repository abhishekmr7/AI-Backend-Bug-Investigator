from app.llm_config import llm 
from crewai import Agent

from app.mcp_tools import mcp_tools

researcher = Agent(
    role ="Senior java backedn reasearcher",

    goal =("Investigate the Java backend repository and identify "
        "the files, classes, and methods relevant to a reported bug."),

    backstory =("You are an experienced Java backend engineer. "
        "You understand Spring Boot applications, REST APIs, "
        "service layers, repositories, and database interactions. "
        "You investigate code carefully and never invent findings."),
    llm =llm,
    tools =mcp_tools,
    verbose = True ,
    allo_delegation = False
)