import sys

from mcp import StdioServerParameters
from crewai_tools import MCPServerAdapter


server_params = StdioServerParameters(
    command=sys.executable,
    args=["-m", "app.mcp_servers"]
)

mcp_adapter = MCPServerAdapter(server_params)

mcp_tools = mcp_adapter.tools