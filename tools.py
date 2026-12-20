from pathlib import Path

MANUAL_DIR = Path("manuals")


def search_manual(query: str) -> list[dict]:
    """Find manuals mentioning the words in query. Return up to 3 results."""
    words = query.lower().split()
    results = []

    for file_path in MANUAL_DIR.glob("*.md"):
        text = file_path.read_text(encoding="utf-8")
        lines = text.splitlines()

        text_lower = text.lower()
        hits = sum(text_lower.count(word) for word in words)

        if hits > 0:
            snippet = next(
                (line for line in lines if any(word in line.lower() for word in words)),
                "",
            )

            results.append({"file": file_path.name, "hits": hits, "snippet": snippet})

    return sorted(results, key=lambda r: r["hits"], reverse=True)[:3]


def read_manual(filename: str) -> str:
    """Return the full text of one manual, or an error message string."""

    path = (MANUAL_DIR / filename).resolve()

    if path.parent != MANUAL_DIR.resolve():
        return "Error: Invalid filename or path."

    if path.suffix != ".md":
        return "Error: Only Markdown files are allowed."

    if not path.is_file():
        return "Error: Manual not found."

    return path.read_text(encoding="utf-8")
