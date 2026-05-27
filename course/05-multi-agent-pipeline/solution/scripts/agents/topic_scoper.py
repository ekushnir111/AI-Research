"""Fixture-driven topic_scoper agent.

Replaces the LLM-driven `topic_scoper_agent.md` from Module 02 with a
deterministic Python stand-in that emits a schema-valid research brief.
Used in tests and in the local pipeline runner.
"""
from __future__ import annotations


def scope(topic: str) -> dict:
    """Take a vague topic string; return a research brief dict.

    Real version: dispatch the LLM with the prompt at
    research-brief/agents/topic_scoper_agent.md and parse the output.
    """
    if not topic or len(topic) < 5:
        raise ValueError("topic must be a non-trivial string")
    statement = (
        f"The phenomenon of {topic} has measurable, structural variation "
        f"across organisations and warrants empirical study."
    )
    qs = [
        {
            "id": "Q1",
            "text": f"How does {topic} vary by team size?",
            "feasible": 4, "novel": 3, "relevant": 5, "avg": 4.0,
        },
        {
            "id": "Q2",
            "text": f"What practices predict positive outcomes in {topic}?",
            "feasible": 4, "novel": 4, "relevant": 5, "avg": 4.33,
        },
        {
            "id": "Q3",
            "text": f"What is the long-term effect of {topic} on retention?",
            "feasible": 3, "novel": 4, "relevant": 5, "avg": 4.0,
        },
    ]
    keywords = [
        f"{topic} survey",
        f"{topic} outcomes",
        f"{topic} qualitative study",
        f"{topic} mixed methods",
        f"{topic} longitudinal",
    ]
    return {"topic": statement, "candidate_questions": qs, "keywords": keywords}
