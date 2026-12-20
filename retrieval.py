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
