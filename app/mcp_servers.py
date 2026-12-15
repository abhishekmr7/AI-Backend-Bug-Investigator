from mcp.server.fastmcp import FastMCP

from app.repository_explorer import list_files, search_code


# Create MCP server
mcp = FastMCP("backend-repository-tools")


@mcp.tool()
def list_repository_files() -> list[str]:
    """List source files in the Java backend repository."""
    return list_files()


@mcp.tool()
def search_repository_code(query: str) -> list[dict]:
    """Search Java backend source code for a keyword."""
    return search_code(query)


if __name__ == "__main__":
    mcp.run(transport="stdio")