"""Fixture-driven bibliography_strategist agent.

Deterministic mock that emits 5 source entries given a research brief.
Replaces the LLM-driven bibliography_strategist_agent.md at runtime in
tests and local pipeline runs.
"""
from __future__ import annotations


def search(brief: dict) -> list[dict]:
    """Take a research brief; return a list of mock source entries.

    Real version: dispatch the LLM and (optionally) Semantic Scholar API.
    """
    if "topic" not in brief or "keywords" not in brief:
        raise ValueError("brief is missing required keys")
    topic = brief["topic"][:60]
    return [
        {
            "id": "S01",
            "citation": f"Patel, R. & Chen, L. (2024). Empirical study of {topic}. JET, 41(3), 220-238.",
            "tier": 1,
            "relevance": "core",
        },
        {
            "id": "S02",
            "citation": f"Okafor, A. (2023). Survey methods for {topic}. MIS Quarterly, 47(2), 88-110.",
            "tier": 2,
            "relevance": "supporting",
        },
        {
            "id": "S03",
            "citation": f"Yamamoto, K. et al. (2022). Longitudinal evidence on {topic}. CHI '22.",
            "tier": 1,
            "relevance": "core",
        },
        {
            "id": "S04",
            "citation": f"Singh, P. (2021). Qualitative findings on {topic}. Org Studies, 42, 511-540.",
            "tier": 2,
            "relevance": "supporting",
        },
        {
            "id": "S05",
            "citation": f"Khan, M. & Lee, J. (2025). Meta-analysis of {topic}. ACM Comp Surveys, 57, 1-32.",
            "tier": 1,
            "relevance": "core",
        },
    ]
