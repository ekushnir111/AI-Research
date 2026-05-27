# Module 14 (Appendix) — Live LLM Integration via DeepSeek

> Time: ~1 hour. Goal: replace Module 05's fixture-driven Python agents with real LLM calls to DeepSeek. The schemas, gates, passport, and orchestrator are unchanged — only the producer side becomes live.

## Why this works architecturally

Every fixture agent in `mini-ars` already has two pieces:

1. **A Markdown prompt** (`<skill>/agents/<name>_agent.md`) — the instructions.
2. **A Python stub** (`scripts/agents/<name>.py`) — the deterministic stand-in for testing.

Real ARS uses the Markdown as the system prompt and dispatches to an LLM. We've been using the Python stub because tests in CI shouldn't burn money or be flaky. Swapping in a live LLM just means replacing step (2):

```mermaid
flowchart LR
    Caller["orchestrator.py"]
    Stub["fixture stub<br/>(deterministic)"]
    Live["live wrapper<br/>(DeepSeek)"]
    Prompt["agent .md file<br/>(same in both)"]
    Schema["JSON Schema<br/>(same in both)"]

    Caller --> Stub
    Caller --> Live
    Live --> Prompt
    Live --> DeepSeek["api.deepseek.com"]
    DeepSeek --> Live
    Live --> Schema
    Stub --> Schema

    classDef fixture fill:#fffbe6,stroke:#d48806
    classDef live fill:#f6ffed,stroke:#389e0d
    class Stub fixture
    class Live live
```

The schemas don't change. The gate doesn't change. The passport doesn't change. Only the producer becomes non-deterministic.

## Why DeepSeek

- OpenAI-compatible API — works with `openai` Python SDK, change `base_url` and `api_key`.
- Native JSON mode (`response_format={"type": "json_object"}`) — reliable structured output.
- Cheap — `deepseek-chat` is roughly $0.27/M input + $1.10/M output tokens. A full mini-ARS run is ~$0.005.
- Sign up at [platform.deepseek.com](https://platform.deepseek.com); $5 free credit on signup.

Model choice:
- **`deepseek-chat`** — general-purpose, fast, cheap. Use this for all 3 agents.
- `deepseek-reasoner` — reasoning model. Overkill for the toy agents; uses 10× more tokens via the thinking trace.

## The JSON-mode discipline

LLMs are bad at obeying schemas when you only ask in prose. Two things make it reliable:

1. **JSON mode enabled** in the API call (`response_format={"type": "json_object"}`). DeepSeek guarantees parseable JSON; what's *in* the JSON is still up to your prompt.
2. **Append a schema-conformance instruction** to the agent's Markdown prompt at runtime. The agent file is written for humans; the LLM needs an explicit reminder: "respond with a single JSON object matching the schema below; no commentary."

Always validate the parsed JSON against the JSON Schema (Module 04's discipline). If validation fails: print the LLM's output + the schema error, optionally retry once with the error in the user message.

## What you'll build (already in solution/)

- **`llm.py`** — thin DeepSeek client.
- **`live_agents.py`** — LLM-driven `scope`, `search`, `synthesize` that mirror Module 05's interface exactly.
- **`run_live_pipeline.py`** — runnable example: 3-agent pipeline against DeepSeek.
- **`tests/test_live.py`** — smoke test that skips when `DEEPSEEK_API_KEY` is unset.

## Common pitfalls

- **No JSON mode.** Plain chat completion will half-emit prose, half-JSON. Validation fails 30% of the time. Use `response_format`.
- **Original Markdown prompt unchanged.** The agent file was written for prose-following execution. Append a runtime schema reminder.
- **No retry on validation failure.** One retry, with the schema error injected into the user message, recovers most failures.
- **Temperature too high.** 0.2 is the sweet spot for structured agents — low enough for reliable JSON, high enough that the synthesis isn't robotic.
- **API key in code.** Always env var (`DEEPSEEK_API_KEY`). Never commit.
- **`deepseek-reasoner` for cheap tasks.** It generates a long chain-of-thought before the answer; you pay for it. Use `deepseek-chat` unless you need R1's reasoning.

## Running it

```bash
# 1. Install
pip install openai

# 2. Get an API key at platform.deepseek.com → "API keys"
export DEEPSEEK_API_KEY="sk-..."

# 3. Run the example
cd course/14-live-llm/solution/
python3 run_live_pipeline.py
```

Output: the same 3-section research brief, real bibliography, real synthesis — but generated live by DeepSeek instead of by the Python stubs.

## How to swap into the orchestrator

The Module 13 orchestrator imports `scope`, `search`, `synthesize` from the fixture stubs. To use live:

```python
import os
if os.environ.get("MINI_ARS_LIVE") == "1":
    from live_agents import scope, search, synthesize
else:
    from agents.topic_scoper import scope
    from agents.bibliography_strategist import search
    from agents.synthesist import synthesize
```

Then `MINI_ARS_LIVE=1 python orchestrator.py run --topic "..."` runs the full pipeline against DeepSeek, including the integrity gate. The gate may now SUSPECT M2 (because real LLM-generated citations are sometimes fabricated). That's the entire point — the gate exists because live generation is fallible.
