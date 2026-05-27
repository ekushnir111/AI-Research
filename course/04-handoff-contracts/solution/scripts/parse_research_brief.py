#!/usr/bin/env python3
"""Parse a research-brief Markdown output into a structured dict.

The Markdown shape is fixed (see Module 02 / 03 SKILL.md Output Schema):

    ### Topic
    <one-sentence statement>

    ### Candidate Research Questions
    1. **Q1** — <text> (F: 4, N: 3, R: 5, avg: 4.0)
    2. **Q2** — <text> (F: ..., N: ..., R: ..., avg: ...)
    3. **Q3** — <text> (F: ..., N: ..., R: ..., avg: ...)

    ### Search Keywords
    - kw1
    - kw2
    ...

This module is import-safe: it never opens files at import time.
"""
from __future__ import annotations

import re
from typing import Any

TOPIC_RE = re.compile(r"^###\s+Topic\s*\n(.+?)(?=\n###|\Z)", re.MULTILINE | re.DOTALL)
QUESTIONS_RE = re.compile(
    r"^###\s+Candidate Research Questions\s*\n(.+?)(?=\n###|\Z)",
    re.MULTILINE | re.DOTALL,
)
KEYWORDS_RE = re.compile(
    r"^###\s+Search Keywords\s*\n(.+?)(?=\n###|\Z)", re.MULTILINE | re.DOTALL
)

QUESTION_LINE_RE = re.compile(
    r"^\s*\d+\.\s*\*\*(Q[1-3])\*\*\s*[—\-]\s*(.+?)\s*"
    r"\(F:\s*(\d+),\s*N:\s*(\d+),\s*R:\s*(\d+),\s*avg:\s*([0-9.]+)\)\s*$"
)


def parse(text: str) -> dict[str, Any]:
    topic_m = TOPIC_RE.search(text)
    questions_m = QUESTIONS_RE.search(text)
    keywords_m = KEYWORDS_RE.search(text)

    if not topic_m:
        raise ValueError("missing '### Topic' section")
    if not questions_m:
        raise ValueError("missing '### Candidate Research Questions' section")
    if not keywords_m:
        raise ValueError("missing '### Search Keywords' section")

    topic = topic_m.group(1).strip()

    questions: list[dict[str, Any]] = []
    for line in questions_m.group(1).splitlines():
        if not line.strip():
            continue
        m = QUESTION_LINE_RE.match(line)
        if not m:
            raise ValueError(f"malformed question line: {line!r}")
        qid, qtext, f, n, r, avg = m.groups()
        questions.append({
            "id": qid,
            "text": qtext.strip(),
            "feasible": int(f),
            "novel": int(n),
            "relevant": int(r),
            "avg": float(avg),
        })

    keywords: list[str] = []
    for line in keywords_m.group(1).splitlines():
        s = line.strip()
        if not s:
            continue
        if not s.startswith("-"):
            raise ValueError(f"keyword line must start with '-': {s!r}")
        keywords.append(s.lstrip("-").strip())

    return {"topic": topic, "candidate_questions": questions, "keywords": keywords}
