import anthropic

client = anthropic.Anthropic(timeout=20.0, max_retries=2)

response = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=300,
    messages=[
        {
            "role": "user",
            "content": "サーバーを再起動する前に確認することを3つ、短く教えてください。",
        }
    ],
)

print(response.content[0].text)
print("tokens in:", response.usage.input_tokens, "out:", response.usage.output_tokens)
