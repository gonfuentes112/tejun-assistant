from pathlib import Path

from retrieval import load_chunks, search_chunks_weighted

MANUAL_DIR = Path("manuals")


def search_manual(query: str) -> list[dict]:
    """Find relevant manuals using weighted bigram retrieval. Return up to 3 unique files."""
    chunks = load_chunks(MANUAL_DIR)

    results = search_chunks_weighted(
        query,
        chunks,
        top_k=len(chunks),
    )

    matches = []
    seen_files = set()

    for result in results:
        filename = result["file"]

        if filename in seen_files:
            continue

        seen_files.add(filename)

        snippet = next(
            (line.strip() for line in result["text"].splitlines() if line.strip()),
            "",
        )

        matches.append(
            {
                "file": filename,
                "heading": result["heading"],
                "hits": result["score"],
                "snippet": snippet,
            }
        )

        if len(matches) == 3:
            break

    return matches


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
