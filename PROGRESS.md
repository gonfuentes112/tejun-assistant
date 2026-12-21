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

## Phase 3: manuals and retrieval (done)

- Built: Search by character bigrams, with a rarity-weighted version, because Japanese has no spaces between words. `retrieval_eval.py`: 10 fixed questions, one per manual. `search_manual` in the agent now uses the weighted search and returns up to 3 different files
- Learned: A rare bigram is not always a meaningful one: grammar fragments such as `めに` got high weights. A bigram found in every chunk has weight `log(1) = 0`. Other top-1 failures came from vocabulary differences and from topics shared by two manuals. 10 questions is a small sample, so these numbers are a signal, not a measurement.
- Cost so far: $0.0008

- Problems found: The model omitted that deleting a file in use by a running process may not free disk space. This will be tested in a future phase.
