## 2026/12/20: Phase 0, setup.

- Built: tejun-assistant folder, uv environment with python 3.12, pytest and ruff.
- Learned: what a token is, why max_tokens is also a cost limit.
- Cost so far: $0.00003160
- Problems found: Dev environment is python 3.11, but uv can create a virtual environment with python 3.12

## 2026/12/20: Phase 1, setup.

- Built: CLI chat with memory and a $5 cost guard
- Learned: messages are resent every call, cost grows with history, the guard stops runaway spending.
- Cost so far: $0.00003210
- Problems found: asked a question about the weather, and the model replied it did not have access, however this is an expected response.

## 2026/12/21: Phase 2, tool calling and the agent loop

- Built: `search_manual` and `read_manual` tools, with a path-traversal check and tests. Wrote the agent loop in `agent.py` (max 5 steps, Pydantic validation of tool arguments, tool errors returned as text, source file shown). Tested the loop without the API using a fake client.
- Learned: the model never runs code, it only asks for a tool call, and my program runs the tool and returns the result. The model's output is untrusted input, so arguments and filenames must be validated. Results vary between runs and `temperature` isn't available, so tests have to check rules, not exact text.
- Cost so far: $0.00017670
- Problems found: the first live answer silently dropped the restart step and was cut off at 800 tokens. Fixed with a prompt change and `max_tokens=1200`. This becomes an eval case ("the answer must contain the restart command").
