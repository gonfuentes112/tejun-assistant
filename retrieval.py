import math
from pathlib import Path


def chunk_manual(filename: str, text: str) -> list[dict]:
    """Split a manual at lines starting with '## '.

    Return:
        [
            {
                "file": filename,
                "heading": "## 手順",
                "text": "..."
            }
        ]

    Text before the first '## ' becomes a chunk with heading '(title)'.
    """
    if not text.strip():
        return []

    chunks = []
    current_heading = "(title)"
    current_lines = []
    inside_fence = False

    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            inside_fence = not inside_fence
            current_lines.append(line)
            continue

        if line.startswith("## ") and not inside_fence:
            chunk_text = "\n".join(current_lines).strip()

            if current_heading != "(title)" or chunk_text:
                chunks.append(
                    {
                        "file": filename,
                        "heading": current_heading,
                        "text": chunk_text,
                    }
                )

            current_heading = line
            current_lines = []
        else:
            current_lines.append(line)

    chunk_text = "\n".join(current_lines).strip()

    if current_heading != "(title)" or chunk_text:
        chunks.append(
            {
                "file": filename,
                "heading": current_heading,
                "text": chunk_text,
            }
        )

    return chunks


def load_chunks(manual_dir: Path) -> list[dict]:
    """Load and chunk every Markdown manual in a directory."""
    chunks = []

    for file_path in sorted(manual_dir.glob("*.md")):
        text = file_path.read_text(encoding="utf-8")
        chunks.extend(chunk_manual(file_path.name, text))

    return chunks


def bigrams(text: str) -> set[str]:
    """Lowercase, remove whitespace, and return every 2-character window."""
    text = "".join(text.lower().split())
    return {text[i : i + 2] for i in range(len(text) - 1)}


def search_chunks(
    query: str,
    chunks: list[dict],
    top_k: int = 3,
) -> list[dict]:
    """Rank chunks by the number of shared bigrams."""
    query_bigrams = bigrams(query)
    results = []

    if not query_bigrams:
        return []

    for chunk in chunks:
        searchable_text = f"{chunk['file']} {chunk['heading']} {chunk['text']}"
        chunk_bigrams = bigrams(searchable_text)
        score = len(query_bigrams & chunk_bigrams)

        if score > 0:
            results.append(
                {
                    "file": chunk["file"],
                    "heading": chunk["heading"],
                    "score": score,
                    "text": chunk["text"],
                }
            )

    results.sort(key=lambda result: result["score"], reverse=True)
    return results[:top_k]


def search_chunks_weighted(
    query: str,
    chunks: list[dict],
    top_k: int = 3,
) -> list[dict]:
    """Rank chunks using bigram overlap weighted by rarity."""
    query_bigrams = bigrams(query)

    if not query_bigrams or not chunks:
        return []

    chunk_bigrams_list = [
        bigrams(f"{chunk['file']} {chunk['heading']} {chunk['text']}")
        for chunk in chunks
    ]

    document_frequency = {}

    for chunk_bigrams in chunk_bigrams_list:
        for bigram in chunk_bigrams:
            document_frequency[bigram] = document_frequency.get(bigram, 0) + 1

    total_chunks = len(chunks)
    results = []

    for chunk, chunk_bigrams in zip(chunks, chunk_bigrams_list):
        shared_bigrams = query_bigrams & chunk_bigrams

        score = sum(
            math.log(total_chunks / document_frequency[bigram])
            for bigram in shared_bigrams
            if document_frequency.get(bigram, 0) > 0
        )

        if score > 0:
            results.append(
                {
                    "file": chunk["file"],
                    "heading": chunk["heading"],
                    "score": score,
                    "text": chunk["text"],
                }
            )

    results.sort(key=lambda result: result["score"], reverse=True)
    return results[:top_k]
