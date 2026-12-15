import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.mcp_servers"]
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            # Discover available tools
            tools = await session.list_tools()

            print("\nAvailable MCP tools:")

            for tool in tools.tools:
                print(f"- {tool.name}: {tool.description}")

            # Test repository search
            print("\nSearching for transfer...")

            result = await session.call_tool(
                "search_repository_code",
                {"query": "transfer"}
            )

            print("\nSearch result:")
            print(result)


if __name__ == "__main__":
    asyncio.run(main())