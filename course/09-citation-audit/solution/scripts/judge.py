"""LLM-as-judge stub.

Deterministic keyword-overlap judge so tests are reproducible. In production
this is replaced by an actual LLM invocation with a calibrated prompt; the
calibration runner (analogue: scripts/test_claim_audit_calibration.py in real
ARS) gates the deployment.
"""
from __future__ import annotations

import re

STOP = {
    "the", "and", "but", "with", "from", "that", "this", "have", "has",
    "for", "are", "were", "was", "been", "being", "their", "they", "than",
    "into", "over", "between", "across", "while", "such", "also", "more",
    "less", "most", "least", "very", "much", "many", "some", "other",
    "which", "where", "when", "what", "would", "could", "should", "must",
    "shall", "will", "about", "before", "after", "during", "through", "only",
}


def _kw(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]{4,}", s.lower()) if w not in STOP}


def judge(claim_text: str, source_text: str | None) -> str:
    """Return one of SUPPORTED, UNSUPPORTED, AMBIGUOUS, RETRIEVAL_FAILED."""
    if source_text is None or not source_text.strip():
        return "RETRIEVAL_FAILED"
    claim_kw = _kw(claim_text)
    source_kw = _kw(source_text)
    if not claim_kw:
        return "AMBIGUOUS"
    overlap = claim_kw & source_kw
    ratio = len(overlap) / len(claim_kw)
    if ratio >= 0.30:
        return "SUPPORTED"
    if ratio >= 0.10:
        return "AMBIGUOUS"
    return "UNSUPPORTED"
