import anthropic

from cost import BudgetExceeded, check_budget, record_usage

MODEL = "claude-haiku-5-5"
SYSTEM = "あなたはIT運用の手順書に詳しいアシスタントです。短く、正確に、日本語で答えてください。分からないことは推測せず「分かりません」と答えてください。"
MAX_HISTORY = 10

client = anthropic.Anthropic(timeout=20.0, max_retries=2)
history: list[dict] = []


def ask(user_text: str) -> tuple[str, float]:
    new_message = {"role": "user", "content": user_text}
    messages = (history + [new_message])[-MAX_HISTORY:]
    if messages[0]["role"] != "user":
        messages.pop(0)
    check_budget()
    response = client.messages.create(
        model=MODEL,
        max_tokens=500,
        system=SYSTEM,
        messages=messages,
    )
    text = response.content[0].text
    history.append(new_message)
    history.append({"role": "assistant", "content": text})
    total = record_usage(response.usage.input_tokens, response.usage.output_tokens)
    return text, total


def main() -> None:
    print("終了するには q と入力してください")
    while True:
        user_text = input("あなた> ").strip()
        if user_text.lower() in ("q", "quit", "exit"):
            break
        if not user_text:
            continue
        try:
            text, total = ask(user_text)
        except BudgetExceeded as e:
            print(e)
            break
        except anthropic.APIError as e:
            print("API error:", e)
            continue
        print(text)
        print(f"[累計コスト ${total:.5f}]")


if __name__ == "__main__":
    main()
