import agent
import itertools
from types import SimpleNamespace as NS


def test_run_tool_valid_call():
    result = agent.run_tool("read_manual", {"filename": "server_restart.md"})

    assert isinstance(result, str)
    assert result.startswith("# Webアプリケーションサーバー再起動手順書")


def test_run_tool_missing_argument():
    result = agent.run_tool("read_manual", {})

    assert isinstance(result, str)
    assert result.startswith("Error:")


def test_run_tool_unknown_tool():
    result = agent.run_tool("unknown_tool", {})

    assert isinstance(result, str)
    assert result.startswith("Error:")


def reply(stop_reason, content):
    return NS(
        stop_reason=stop_reason,
        content=content,
        usage=NS(input_tokens=10, output_tokens=5),
    )


def install_fake(monkeypatch, replies):
    class FakeMessages:
        def create(self, **kwargs):
            return next(replies)

    monkeypatch.setattr(
        agent,
        "client",
        NS(messages=FakeMessages()),
    )
    monkeypatch.setattr(agent, "check_budget", lambda: None)
    monkeypatch.setattr(agent, "record_usage", lambda i, o: 0.0)


def test_answer_reads_manual_then_answers(monkeypatch):
    replies = iter(
        [
            reply(
                "tool_use",
                [
                    NS(
                        type="tool_use",
                        id="t1",
                        name="read_manual",
                        input={"filename": "server_restart.md"},
                    )
                ],
            ),
            reply("end_turn", [NS(type="text", text="done")]),
        ]
    )

    install_fake(monkeypatch, replies)

    text, files = agent.answer("q")

    assert text == "done"
    assert files == ["server_restart.md"]


def test_answer_stops_after_max_steps(monkeypatch):
    forever = itertools.repeat(
        reply(
            "tool_use",
            [
                NS(
                    type="tool_use",
                    id="t1",
                    name="nope",
                    input={},
                )
            ],
        )
    )

    install_fake(monkeypatch, forever)

    text, _ = agent.answer("q")

    assert text.startswith("Stopped")


def test_answer_does_not_record_missing_manual(monkeypatch):
    replies = iter(
        [
            reply(
                "tool_use",
                [
                    NS(
                        type="tool_use",
                        id="t1",
                        name="read_manual",
                        input={"filename": "nope.md"},
                    )
                ],
            ),
            reply("end_turn", [NS(type="text", text="Manual not found.")]),
        ]
    )

    install_fake(monkeypatch, replies)

    text, files = agent.answer("q")

    assert text == "Manual not found."
    assert files == []


def test_run_tool_rejects_invalid_argument_type():
    result = agent.run_tool(
        "search_manual",
        {"query": 123},
    )

    assert isinstance(result, str)
    assert result.startswith("Error:")


def test_answer_flags_truncated_response(monkeypatch):
    replies = iter(
        [
            reply("max_tokens", [NS(type="text", text="回答の途中...")]),
        ]
    )

    install_fake(monkeypatch, replies)

    text, files = agent.answer("q")

    assert "回答の途中..." in text
    assert "途中で切れている可能性があります" in text
    assert files == []
