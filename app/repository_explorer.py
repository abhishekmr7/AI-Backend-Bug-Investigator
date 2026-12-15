
from pathlib import Path

REPO_PATH = Path(r"C:\GitRepos\Backend")


def list_files():
    ignored_dirs = {
        ".git",
        "target",
        ".idea",
        ".vscode"
    }

    files = []

    for path in REPO_PATH.rglob("*"):
        if not path.is_file():
            continue

        if any(part in ignored_dirs for part in path.parts):
            continue

        if path.suffix in {
            ".java", ".xml", ".yml",
            ".yaml", ".sql", ".properties"
        }:
            files.append(str(path.relative_to(REPO_PATH)))

    return files


def search_code(query: str):
    results = []

    for relative_path in list_files():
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
                            "line": line.strip()
                        })

        except OSError:
            continue

    return results


if __name__ == "__main__":

    search_query = "transfer"

    matches = search_code(search_query)

    print(f"Searching for: {search_query}")

    for match in matches:
        print(f"\nFile: {match['file_path']}")
        print(f"Line: {match['line_number']}")
        print(f"Code: {match['line']}")

    print(f"\nTotal matches: {len(matches)}")
