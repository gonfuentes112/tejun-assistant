import anthropic
import json
import sys
from pydantic import BaseModel, ValidationError
import os


import tools
from cost import check_budget, record_usage

MODEL = "claude-haiku-5-5"
MAX_STEPS = 5
SYSTEM = (
    "あなたはIT運用の手順書アシスタントです。"
    "手順書の内容に基づいて日本語で答え、使った手順書のファイル名を必ず示してください。"
    "手順書に書かれていないことは「手順書に記載がありません」と答えてください。"
    "手順は番号付きで、コマンドを省略せずに、簡潔に答えてください"
)

TOOLS = [
    {
        "name": "search_manual",
        "description": (
            "Search IT operation manuals by space-separated keywords. "
            "Returns up to three matching manuals, including filename, "
            "hit count, and a matching text snippet. "
            "Use this when you need to find relevant manuals."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "スペース区切りのキーワード",
                }
            },
            "required": ["query"],
        },
    },
    {
        "name": "read_manual",
        "description": (
            "Read the complete contents of one IT operation manual. "
            "Returns the manual text or an error message. "
            "Use this after identifying a relevant manual."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "filename": {
                    "type": "string",
                    "description": "読み込む手順書のファイル名",
                }
            },
            "required": ["filename"],
        },
    },
]

client = anthropic.Anthropic(timeout=20.0, max_retries=2)


class SearchArgs(BaseModel):
    query: str


class ReadArgs(BaseModel):
    filename: str


def run_tool(name: str, args: dict) -> str:
    """Validate args with Pydantic, run the function, return a string.
    Never raise: on bad tool name or bad args, return a message starting with 'Error:'.
    """

    try:
        if name == "search_manual":
            validated = SearchArgs.model_validate(args)
            return json.dumps(
                tools.search_manual(validated.query),
                ensure_ascii=False,
            )

        elif name == "read_manual":
            validated = ReadArgs.model_validate(args)
            return tools.read_manual(validated.filename)

        else:
            return f"Error: Unknown tool '{name}'."

    except ValidationError as e:
        return f"Error: Invalid arguments: {e}"

    except Exception as e:
        print(
            f"[Tool Error] {name}: {type(e).__name__}: {e}",
            file=sys.stderr,
        )
        return f"Error: Tool execution failed: {type(e).__name__}"


def answer(question: str) -> tuple[str, list[str]]:
    messages = [{"role": "user", "content": question}]
    files_used: list[str] = []

    for _ in range(MAX_STEPS):
        check_budget()

        response = client.messages.create(
            model=MODEL,
            max_tokens=1200,
            system=SYSTEM,
            tools=TOOLS,
            messages=messages,
        )
        if os.environ.get("DEBUG"):
            print(
                "step:",
                response.stop_reason,
                [b.name for b in response.content if b.type == "tool_use"],
                file=sys.stderr,
            )

        record_usage(
            response.usage.input_tokens,
            response.usage.output_tokens,
        )

        if response.stop_reason != "tool_use":
            answer_text = "\n".join(
                block.text for block in response.content if block.type == "text"
            )

            if response.stop_reason == "max_tokens":
                answer_text += (
                    "\n\n[注意] 回答が最大トークン数に達したため、"
                    "途中で切れている可能性があります。"
                )

            return answer_text, files_used

        # Preserve the model's complete response, including all tool requests.
        messages.append(
            {
                "role": "assistant",
                "content": response.content,
            }
        )

        results = []

        # Process every tool request in the response.
        for block in response.content:
            if block.type == "tool_use":
                output = run_tool(block.name, block.input)

                if block.name == "read_manual" and not output.startswith("Error:"):
                    filename = block.input.get("filename")
                    if filename and filename not in files_used:
                        files_used.append(filename)

                results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": output,
                    }
                )

        messages.append(
            {
                "role": "user",
                "content": results,
            }
        )

    return "Stopped: too many steps without an answer.", files_used


if __name__ == "__main__":
    text, files = answer(input("質問> "))
    print(text)
    print("使用した手順書:", files)
