"""Live LLM-driven versions of the 3 fixture agents from Module 05.

Each function:
  1. Loads the agent's Markdown prompt file (the system prompt).
  2. Appends a strict schema-conformance instruction.
  3. Sends the input as a JSON-encoded user message.
  4. Parses the response as JSON.
  5. Validates against the JSON Schema.
  6. Returns the validated structure.

Drop-in replacement for the fixture stubs:
    from live_agents import scope, search, synthesize  # instead of agents.*
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from llm import complete_json  # noqa: E402

# Locate course root (HERE = course/14-live-llm/solution/)
COURSE_ROOT = HERE.parents[2]

AGENT_PROMPTS = {
    "topic_scoper": COURSE_ROOT / "02-prompt-as-code" / "solution"
        / "research-brief" / "agents" / "topic_scoper_agent.md",
    "bibliography_strategist": COURSE_ROOT / "05-multi-agent-pipeline" / "solution"
        / "research-brief" / "agents" / "bibliography_strategist_agent.md",
    "synthesist": COURSE_ROOT / "05-multi-agent-pipeline" / "solution"
        / "research-brief" / "agents" / "synthesist_agent.md",
}

SCHEMAS = {
    "research_brief": COURSE_ROOT / "05-multi-agent-pipeline" / "solution"
        / "contracts" / "research_brief.schema.json",
    "bibliography": COURSE_ROOT / "05-multi-agent-pipeline" / "solution"
        / "contracts" / "bibliography.schema.json",
    "synthesis": COURSE_ROOT / "05-multi-agent-pipeline" / "solution"
        / "contracts" / "synthesis.schema.json",
}


def _load_prompt(agent_name: str) -> str:
    return AGENT_PROMPTS[agent_name].read_text()


def _load_schema(schema_name: str) -> dict:
    return json.loads(SCHEMAS[schema_name].read_text())


def _validate(data: object, schema_name: str) -> None:
    schema = _load_schema(schema_name)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(data)


def _schema_instruction(schema_name: str) -> str:
    """A runtime suffix appended to the agent's prompt for JSON discipline."""
    schema = _load_schema(schema_name)
    return (
        "\n\n## RUNTIME OUTPUT CONTRACT\n\n"
        "Respond with a **single JSON object** that exactly matches the schema below. "
        "No commentary, no Markdown fences, no surrounding prose. "
        "Every required field must be present. "
        "Ensure all integers, strings, and arrays are in the correct shape.\n\n"
        "```json\n" + json.dumps(schema, indent=2) + "\n```\n"
    )


def _dispatch(
    agent: str,
    schema: str,
    payload: dict,
    *,
    max_retries: int = 1,
) -> object:
    """Load the agent prompt, dispatch to DeepSeek, validate; retry once on validation failure."""
    system = _load_prompt(agent) + _schema_instruction(schema)
    user = json.dumps(payload, ensure_ascii=False)
    last_err: str | None = None
    for attempt in range(max_retries + 1):
        if attempt > 0 and last_err:
            user = json.dumps({
                "previous_output_was_invalid": True,
                "error": last_err,
                "retry_instruction": "Re-emit the JSON object now, conformant to the schema.",
                "original_payload": payload,
            }, ensure_ascii=False)
        result = complete_json(system, user)
        try:
            _validate(result, schema)
            return result
        except Exception as e:  # noqa: BLE001
            last_err = str(e)
            if attempt == max_retries:
                raise RuntimeError(
                    f"agent={agent} schema={schema} failed validation after "
                    f"{attempt + 1} attempt(s): {last_err}\n"
                    f"last LLM output: {result!r}"
                ) from e
    return result  # unreachable


# -- public API ------------------------------------------------------------

def scope(topic: str) -> dict:
    """Phase-1 agent: produce a research brief from a topic string."""
    if not topic or len(topic) < 5:
        raise ValueError("topic must be a non-trivial string")
    return _dispatch("topic_scoper", "research_brief", {"topic": topic})


def search(brief: dict) -> list[dict]:
    """Phase-2 agent: produce a bibliography from the research brief.

    The bibliography schema is an array at the top level; we ask the LLM to
    return {"sources": [...]} and unwrap it (JSON mode requires an object root).
    """
    if "topic" not in brief or "keywords" not in brief:
        raise ValueError("brief is missing required keys")
    # Build a wrapper schema instruction since JSON mode requires an object root.
    HERE_FN = "search"
    system = (
        _load_prompt("bibliography_strategist")
        + "\n\n## RUNTIME OUTPUT CONTRACT\n\n"
        + "Respond with a JSON object of the form `{\"sources\": [...]}` "
        + "where the `sources` array satisfies the bibliography schema below. "
        + "Emit at least 5 sources. At least one must have tier=1 and "
        + "relevance=\"core\".\n\n"
        + "```json\n" + json.dumps(_load_schema("bibliography"), indent=2) + "\n```\n"
    )
    user = json.dumps({"brief": brief}, ensure_ascii=False)
    result = complete_json(system, user)
    sources = result.get("sources") if isinstance(result, dict) else result
    if not isinstance(sources, list):
        raise RuntimeError(f"search: expected 'sources' list, got {result!r}")
    _validate(sources, "bibliography")
    return sources


def synthesize(brief: dict, sources: list[dict]) -> dict:
    """Phase-3 agent: produce a synthesis from brief + sources."""
    if not sources:
        raise ValueError("synthesist cannot run with empty bibliography")
    return _dispatch(
        "synthesist", "synthesis",
        {"brief": brief, "sources": sources},
    )
