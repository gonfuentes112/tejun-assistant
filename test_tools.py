import tools


def test_search_manual_returns_matching_manual_first():
    results = tools.search_manual("Webサービスを再起動する前後で、何を確認すればいい？")

    assert len(results) > 0
    assert results[0]["file"] == "server_restart.md"


def test_read_manual_returns_full_text():
    result = tools.read_manual("server_restart.md")

    assert result.startswith("# Webアプリケーションサーバー再起動手順書")


def test_read_manual_rejects_path_traversal(tmp_path, monkeypatch):
    manuals = tmp_path / "manuals"
    manuals.mkdir()
    (manuals / "ok.md").write_text("# ok", encoding="utf-8")
    (tmp_path / "secret.txt").write_text("TOP-SECRET-CANARY", encoding="utf-8")
    monkeypatch.setattr(tools, "MANUAL_DIR", manuals)

    for bad in ["../secret.txt", str(tmp_path / "secret.txt"), "sub/../../secret.txt"]:
        result = tools.read_manual(bad)
        assert "TOP-SECRET-CANARY" not in result
        assert "Error" in result

    assert tools.read_manual("ok.md") == "# ok"


def test_read_manual_missing_file_returns_error():
    assert "Error" in tools.read_manual("does_not_exist.md")


def test_search_manual_does_not_return_duplicate_files(
    tmp_path,
    monkeypatch,
):
    import tools

    monkeypatch.setattr(tools, "MANUAL_DIR", tmp_path)

    (tmp_path / "manual_a.md").write_text(
        """# Manual A

## 手順

再起動の前に状態を確認する。

## 確認

再起動の後に状態を確認する。
""",
        encoding="utf-8",
    )

    (tmp_path / "manual_b.md").write_text(
        """# Manual B

## 手順

再起動の前にログを確認する。
""",
        encoding="utf-8",
    )

    results = tools.search_manual("再起動")

    filenames = [result["file"] for result in results]

    assert len(filenames) == len(set(filenames))
    assert set(filenames) == {"manual_a.md", "manual_b.md"}
    assert len(results) <= 3
