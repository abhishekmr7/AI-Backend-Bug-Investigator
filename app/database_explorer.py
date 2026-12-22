"""Read-only PostgreSQL helpers used by the MCP server (mirrors repository_explorer.py).

Connection is configured through the DATABASE_URL environment variable, e.g.
    DATABASE_URL=postgresql://user:password@localhost:5432/appdb
Every function returns JSON-serialisable data (or {"error": ...}) so agents can
consume the result directly.
"""

import os
import re
from datetime import date, datetime, time
from decimal import Decimal
from uuid import UUID

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv()

MAX_ROWS = 100
STATEMENT_TIMEOUT_MS = 10_000

_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_$]*$")
_FORBIDDEN = re.compile(
    r"\b(insert|update|delete|drop|alter|create|truncate|grant|revoke|"
    r"copy|call|do|merge|vacuum|reindex|lock|set|reset)\b",
    re.IGNORECASE,
)


def _connect():
    url = os.getenv("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL is not set")

    conn = psycopg.connect(
        url,
        row_factory=dict_row,
        options=f"-c statement_timeout={STATEMENT_TIMEOUT_MS}",
    )
    conn.read_only = True  # server-enforced read-only transaction
    return conn


def _jsonable(value):
    if isinstance(value, (datetime, date, time)):
        return value.isoformat()
    if isinstance(value, (Decimal, UUID)):
        return str(value)
    if isinstance(value, (bytes, bytearray, memoryview)):
        return f"<binary {len(value)} bytes>"
    return value


def _clean_rows(rows):
    return [{k: _jsonable(v) for k, v in row.items()} for row in rows]


def _validate_identifier(name: str):
    if not _IDENTIFIER.match(name or ""):
        raise ValueError(f"Invalid identifier: {name!r}")


def validate_select(sql: str) -> str:
    """Return a cleaned single SELECT/WITH statement or raise ValueError."""
    cleaned = re.sub(r"--[^\n]*|/\*.*?\*/", " ", sql, flags=re.DOTALL).strip()
    cleaned = cleaned.rstrip(";").strip()

    if not cleaned:
        raise ValueError("Empty query")
    if ";" in cleaned:
        raise ValueError("Only a single statement is allowed")
    if not re.match(r"^(select|with)\b", cleaned, re.IGNORECASE):
        raise ValueError("Only SELECT queries are allowed")
    if _FORBIDDEN.search(cleaned):
        raise ValueError("Query contains a forbidden keyword (read-only access)")
    return cleaned


def _fetch(sql: str, params=None, limit: int = MAX_ROWS):
    with _connect() as conn, conn.cursor() as cur:
        cur.execute(sql, params)
        rows = cur.fetchmany(limit + 1)

    truncated = len(rows) > limit
    return _clean_rows(rows[:limit]), truncated


def list_tables(schema: str = "public"):
    try:
        rows, _ = _fetch(
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_schema = %s AND table_type = 'BASE TABLE' "
            "ORDER BY table_name",
            (schema,),
            limit=1000,
        )
        return [r["table_name"] for r in rows]
    except Exception as exc:
        return {"error": str(exc)}


def describe_table(table: str, schema: str = "public"):
    """Columns, primary keys, foreign keys and indexes of a table."""
    try:
        _validate_identifier(table)
        columns, _ = _fetch(
            "SELECT column_name, data_type, is_nullable, column_default "
            "FROM information_schema.columns "
            "WHERE table_schema = %s AND table_name = %s "
            "ORDER BY ordinal_position",
            (schema, table),
            limit=500,
        )
        if not columns:
            return {"error": f"Table {schema}.{table} not found"}

        constraints, _ = _fetch(
            "SELECT tc.constraint_type, tc.constraint_name, kcu.column_name, "
            "ccu.table_name AS foreign_table, ccu.column_name AS foreign_column "
            "FROM information_schema.table_constraints tc "
            "JOIN information_schema.key_column_usage kcu "
            "  ON tc.constraint_name = kcu.constraint_name "
            " AND tc.table_schema = kcu.table_schema "
            "LEFT JOIN information_schema.constraint_column_usage ccu "
            "  ON tc.constraint_name = ccu.constraint_name "
            " AND tc.constraint_type = 'FOREIGN KEY' "
            "WHERE tc.table_schema = %s AND tc.table_name = %s",
            (schema, table),
            limit=500,
        )
        indexes, _ = _fetch(
            "SELECT indexname, indexdef FROM pg_indexes "
            "WHERE schemaname = %s AND tablename = %s",
            (schema, table),
            limit=100,
        )
        return {
            "table": f"{schema}.{table}",
            "columns": columns,
            "constraints": constraints,
            "indexes": indexes,
        }
    except Exception as exc:
        return {"error": str(exc)}


def sample_rows(table: str, limit: int = 5, schema: str = "public"):
    try:
        _validate_identifier(table)
        _validate_identifier(schema)
        limit = max(1, min(int(limit), MAX_ROWS))
        rows, _ = _fetch(
            f'SELECT * FROM "{schema}"."{table}" LIMIT {limit}', limit=limit
        )
        return rows
    except Exception as exc:
        return {"error": str(exc)}


def run_query(sql: str):
    """Run a read-only SELECT and return {"rows": [...], "row_count": n, "truncated": bool}."""
    try:
        cleaned = validate_select(sql)
        rows, truncated = _fetch(cleaned)
        return {"rows": rows, "row_count": len(rows), "truncated": truncated}
    except Exception as exc:
        return {"error": str(exc)}


if __name__ == "__main__":
    print("Tables:", list_tables())
