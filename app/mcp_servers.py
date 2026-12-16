
from mcp.server.fastmcp import FastMCP

from app.repository_explorer import (
    list_files,
    search_code,
    read_file
)


mcp = FastMCP("backend-repository-tools")


@mcp.tool()
def list_repository_files(path_filter: str = "") -> list[str]:
    """List supported source files, optionally filtering by path."""

    files = list_files()

    if path_filter:
        files = [
            file for file in files
            if path_filter.lower() in file.lower()
        ]

    return files[:200]


@mcp.tool()
def search_repository_code(
    query: str,
    max_results: int = 30
) -> list[dict]:
    """Search source code and return a limited number of matching lines."""

    return search_code(
        query=query,
        max_results=max_results
    )


@mcp.tool()
def read_repository_file(
    relative_path: str,
    start_line: int = 1,
    max_lines: int = 100
) -> str:
    """Read a specific section of a source file with line numbers."""

    return read_file(
        relative_path=relative_path,
        start_line=start_line,
        max_lines=max_lines
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
