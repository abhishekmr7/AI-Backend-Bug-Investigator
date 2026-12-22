
from pathlib import Path

REPO_PATH = Path(r"C:\GitRepos\Backend")

SUPPORTED_EXTENSIONS = {
    ".java",
    ".xml",
    ".yml",
    ".yaml",
    ".sql",
    ".properties"
}

IGNORED_DIRS = {
    ".git",
    "target",
    ".idea",
    ".vscode",
    "__pycache__"
}

MAX_SEARCH_RESULTS = 30
MAX_READ_LINES = 100
MAX_READ_CHARS = 12000


def get_repository_files(path_filter: str = "") -> list[str]:
    """Return supported repository files with optional path filtering."""

    if not REPO_PATH.exists():
        raise FileNotFoundError(
            f"Backend repository not found: {REPO_PATH}"
        )

    files = []

    for path in REPO_PATH.rglob("*"):

        if not path.is_file():
            continue

        relative_path = path.relative_to(REPO_PATH)

        if any(part in IGNORED_DIRS for part in relative_path.parts):
            continue

        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        relative_path_str = str(relative_path)

        if (
            path_filter
            and path_filter.lower() not in relative_path_str.lower()
        ):
            continue

        files.append(relative_path_str)

    return sorted(files)


def list_files() -> list[str]:
    """List all supported repository files."""

    return get_repository_files()


def search_code(
    query: str,
    max_results: int = MAX_SEARCH_RESULTS,
    path_filter: str = ""
) -> list[dict]:
    """Search source code, optionally within a specific path."""

    results = []

    if not query.strip():
        return results

    max_results = max(
        1,
        min(max_results, MAX_SEARCH_RESULTS)
    )

    for relative_path in get_repository_files(path_filter):

        file_path = REPO_PATH / relative_path

        try:
            with open(
                file_path,
                "r",
                encoding="utf-8",
                errors="ignore"
            ) as file:

                for line_number, line in enumerate(file, start=1):

                    if query.lower() in line.lower():

                        results.append({
                            "file_path": relative_path,
                            "line_number": line_number,
                            "line": line.strip()[:300]
                        })

                        if len(results) >= max_results:
                            return results

        except OSError:
            continue

    return results


def read_file(
    relative_path: str,
    start_line: int = 1,
    max_lines: int = MAX_READ_LINES
) -> str:

    file_path = (REPO_PATH / relative_path).resolve()

    if not file_path.is_relative_to(REPO_PATH.resolve()):
        raise ValueError(
            "Access outside repository is not allowed"
        )

    if not file_path.is_file():
        raise FileNotFoundError(
            f"File not found: {relative_path}"
        )

    if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError("Unsupported file type")

    if start_line < 1:
        raise ValueError("start_line must be at least 1")

    max_lines = max(
        1,
        min(max_lines, MAX_READ_LINES)
    )

    with open(
        file_path,
        "r",
        encoding="utf-8",
        errors="ignore"
    ) as file:

        lines = file.readlines()

    selected_lines = lines[
        start_line - 1 : start_line - 1 + max_lines
    ]

    output = []
    total_chars = 0

    for line_number, line in enumerate(
        selected_lines,
        start=start_line
    ):

        formatted_line = f"{line_number}: {line.rstrip()}"

        if total_chars + len(formatted_line) > MAX_READ_CHARS:
            output.append(
                "... Output truncated due to character limit."
            )
            break

        output.append(formatted_line)
        total_chars += len(formatted_line)

    if not output:
        return "No content found in the requested line range."

    return "\n".join(output)
