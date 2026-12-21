from retrieval import (
    chunk_manual,
    load_chunks,
    bigrams,
    search_chunks,
    search_chunks_weighted,
)


def test_chunk_manual_splits_sections():
    text = """# Server Restart

Introduction.

## 前提

Requirements.

## 手順

Restart the service.

## 確認

Check the service.
"""
    chunks = chunk_manual("server_restart.md", text)

    assert len(chunks) == 4
    assert chunks[0]["heading"] == "(title)"
    assert chunks[1]["heading"] == "## 前提"
    assert chunks[2]["heading"] == "## 手順"
    assert chunks[2]["text"] == "Restart the service."
    assert chunks[3]["heading"] == "## 確認"


def test_heading_inside_code_fence_does_not_split_chunk():
    text = """# Disk Space Check

## 手順

Check the disk usage:

```bash
df -h
## This is a shell comment, not a section
du -sh /var/log/*
```

## 確認

Check the available space.
"""
    chunks = chunk_manual("disk_space.md", text)

    assert len(chunks) == 3
    assert chunks[1]["heading"] == "## 手順"
    assert "## This is a shell comment, not a section" in chunks[1]["text"]
    assert chunks[2]["heading"] == "## 確認"


def test_every_chunk_keeps_filename():
    text = """# Example

Introduction.

## 前提

Requirements.

## 手順

Instructions.
"""
    chunks = chunk_manual("example.md", text)

    assert len(chunks) == 3
    assert all(chunk["file"] == "example.md" for chunk in chunks)


def test_empty_manual_returns_empty_list():
    assert chunk_manual("empty.md", "") == []


def test_load_chunks_reads_files_in_filename_order(tmp_path):
    (tmp_path / "b_manual.md").write_text(
        "# B Manual\n\n## 手順\n\nDo B.",
        encoding="utf-8",
    )
    (tmp_path / "a_manual.md").write_text(
        "# A Manual\n\n## 確認\n\nCheck A.",
        encoding="utf-8",
    )

    chunks = load_chunks(tmp_path)

    assert [chunk["file"] for chunk in chunks] == [
        "a_manual.md",
        "a_manual.md",
        "b_manual.md",
        "b_manual.md",
    ]
    assert chunks[1]["heading"] == "## 確認"
    assert chunks[1]["text"] == "Check A."
    assert chunks[3]["heading"] == "## 手順"
    assert chunks[3]["text"] == "Do B."


def test_indented_code_fence_does_not_split_chunk():
    text = """# Log Check

## 手順

3. ログを確認する

   ```bash
   journalctl -u myapp
   ## This is a shell comment
   ```

## 確認

Check the logs.
"""
    chunks = chunk_manual("log_check.md", text)

    assert len(chunks) == 3
    assert chunks[1]["heading"] == "## 手順"
    assert "## This is a shell comment" in chunks[1]["text"]
    assert chunks[2]["heading"] == "## 確認"


def test_manual_without_title_does_not_create_empty_title_chunk():
    text = """## 前提

Requirements.

## 手順

Instructions.
"""
    chunks = chunk_manual("example.md", text)

    assert len(chunks) == 2
    assert chunks[0]["heading"] == "## 前提"
    assert chunks[1]["heading"] == "## 手順"


def test_bigrams_returns_character_pairs():
    assert bigrams("再起動") == {"再起", "起動"}


def test_bigrams_removes_whitespace():
    assert bigrams("再 起\n動") == {"再起", "起動"}


def test_bigrams_one_character_returns_empty_set():
    assert bigrams("再") == set()


def test_restart_chunk_ranks_above_unrelated_chunk():
    chunks = [
        {
            "file": "database.md",
            "heading": "## バックアップ",
            "text": "データベースのバックアップを確認する。",
        },
        {
            "file": "server_restart.md",
            "heading": "## 手順",
            "text": "Webサービスを再起動する。",
        },
    ]

    results = search_chunks("再起動", chunks)

    assert results[0]["file"] == "server_restart.md"


def test_long_japanese_query_finds_restart_chunk():
    chunks = [
        {
            "file": "server_restart.md",
            "heading": "## 手順",
            "text": "Webアプリケーションのサービスを再起動する。",
        },
        {
            "file": "backup_restore.md",
            "heading": "## 手順",
            "text": "バックアップからデータを復元する。",
        },
    ]

    results = search_chunks("サーバー再起動の手順を教えて", chunks)

    assert results
    assert results[0]["file"] == "server_restart.md"


def test_rare_shared_bigram_ranks_above_common_bigram():
    chunks = [
        {"file": "rare.md", "heading": "", "text": "再起 起動"},
        {"file": "common_a.md", "heading": "", "text": "起動"},
        {"file": "common_b.md", "heading": "", "text": "起動"},
    ]

    results = search_chunks_weighted("再起 起動", chunks)

    assert results[0]["file"] == "rare.md"
    assert results[0]["score"] > 0


def test_rare_shared_bigram_ranks_above_common_bigrams():
    chunks = [
        {"file": "1.md", "heading": "", "text": "xy"},
        {"file": "2.md", "heading": "", "text": "ab-cd"},
        {"file": "3.md", "heading": "", "text": "ab-cd"},
        {"file": "4.md", "heading": "", "text": "ab-cd"},
        {"file": "5.md", "heading": "", "text": "zz"},
    ]

    query = "xy ab cd"

    simple_results = search_chunks(query, chunks)
    weighted_results = search_chunks_weighted(query, chunks)

    assert simple_results[0]["file"] == "2.md"
    assert weighted_results[0]["file"] == "1.md"
