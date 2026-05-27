"""Pluggable citation verifiers — mock + Protocol.

Mirrors the real ARS scripts/semantic_scholar_client.py pattern: clients raise
*Unavailable on degradation; the gate consumes (FOUND, NOT_FOUND, Unavailable)
and decides the verdict.
"""
from __future__ import annotations

from typing import Protocol


class VerifierUnavailable(Exception):
    """Raised when the verifier cannot reach the external lookup service."""


class CitationVerifier(Protocol):
    def verify(self, citation: str) -> str:
        """Return 'FOUND' or 'NOT_FOUND'; raise VerifierUnavailable on outage."""
        ...


class MockVerifier:
    """Verifies citations against an in-memory corpus.

    Each entry in `corpus` is a substring; a citation FOUND when any corpus
    entry is a substring of the citation. Optionally flips into unavailable
    mode for testing INSUFFICIENT_EVIDENCE paths.
    """
    def __init__(self, corpus: list[str], *, unavailable: bool = False) -> None:
        self._corpus = list(corpus)
        self._unavailable = unavailable

    def verify(self, citation: str) -> str:
        if self._unavailable:
            raise VerifierUnavailable("MockVerifier outage simulation")
        for entry in self._corpus:
            if entry in citation:
                return "FOUND"
        return "NOT_FOUND"


class CompositeVerifier:
    """Try each verifier in order; fall through on VerifierUnavailable.

    Mirrors v3.9 S2 → OpenAlex → Crossref triangulation. Returns the first
    definitive answer (FOUND or NOT_FOUND); raises VerifierUnavailable only
    when every backend is down.
    """
    def __init__(self, backends: list[CitationVerifier]) -> None:
        if not backends:
            raise ValueError("CompositeVerifier requires at least one backend")
        self._backends = list(backends)

    def verify(self, citation: str) -> str:
        last_exc: Exception | None = None
        for b in self._backends:
            try:
                return b.verify(citation)
            except VerifierUnavailable as e:
                last_exc = e
                continue
        raise VerifierUnavailable(f"all backends unavailable: {last_exc}")
