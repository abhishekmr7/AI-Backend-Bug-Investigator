
from mcp.server.fastmcp import FastMCP

from app.repository_explorer import (
    get_repository_files,
    search_code,
    read_file
)


from app.database_explorer import (
    list_tables,
    describe_table,
    sample_rows,
    run_query
)


mcp = FastMCP("backend-repository-tools")


@mcp.tool()
def list_repository_files(
    path_filter: str = "",
    max_results: int = 100
) -> list[str]:
    """List supported source files, optionally filtering by repository path."""

    files = get_repository_files(path_filter)

    max_results = max(1, min(max_results, 200))

    return files[:max_results]


@mcp.tool()
def search_repository_code(
    query: str,
    max_results: int = 15,
    path_filter: str = ""
) -> list[dict]:
    """Search source code, optionally within a specific repository path."""

    return search_code(
        query=query,
        max_results=max_results,
        path_filter=path_filter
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


@mcp.tool()
def list_database_tables(schema: str = "public") -> list[str] | dict:
    """List tables in the application database schema (read-only)."""

    return list_tables(schema)


@mcp.tool()
def describe_database_table(table: str, schema: str = "public") -> dict:
    """Show columns, keys, foreign keys and indexes of a database table."""

    return describe_table(table, schema)


@mcp.tool()
def sample_database_rows(
    table: str,
    limit: int = 5,
    schema: str = "public"
) -> list[dict] | dict:
    """Return a few sample rows from a database table."""

    return sample_rows(table, limit, schema)


@mcp.tool()
def query_database(sql: str) -> dict:
    """Run a read-only SELECT query (max 100 rows) on the application database."""

    return run_query(sql)


if __name__ == "__main__":
    mcp.run(transport="stdio")
