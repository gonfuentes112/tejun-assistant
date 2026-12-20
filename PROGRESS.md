2026/12/20: Phase 0, setup.
Built: tejun-assistant folder, uv environment with python 3.12, pytest and ruff.
Learned: what a token is, why max_tokens is also a cost limit.
Cost so far: $0.00003160
Problems found: Dev environment is python 3.11, but uv can create a virtual environment with python 3.12

2026/12/20: Phase 1, setup.
Built: CLI chat with memory and a $5 cost guard
Learned: messages are resent every call, cost grows with history, the guard stops runaway spending
Cost so far: $0.00003210
Problems found: asked a question about the weather, and the model replied it did not have access, however this is an expected response
