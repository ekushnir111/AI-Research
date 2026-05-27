# Exercise — Implement all 7 failure-mode checks

## Goal

Extend `integrity_checks.py` from Module 06 to cover M1–M7. Wire M2 to a pluggable verifier. Add INSUFFICIENT_EVIDENCE handling.

## Steps

### 1. The verifier interface

In `mini-ars/scripts/verifiers.py`:

```python
from typing import Protocol

class CitationVerifier(Protocol):
    def verify(self, citation: str) -> str:
        """Return 'FOUND', 'NOT_FOUND', or raise VerifierUnavailable."""
```

Plus:

- `class VerifierUnavailable(Exception)` — the degradation signal.
- `class MockVerifier` — takes a `corpus: list[str]` at construction; `verify()` returns FOUND if the citation matches any substring in the corpus.

### 2. Extend `integrity_checks.py`

Add functions:

- `check_m1(brief, sources, synthesis)` — Implementation bug. Mock: flag if `synthesis["topic"]` doesn't match `brief["topic"]` (a "two adapters disagree" stand-in).
- `check_m3(synthesis)` — Result hallucination. Mock: flag any contradiction string mentioning explicit numbers without a citation.
- `check_m5(brief, synthesis)` — Bug-as-insight. Mock: flag if synthesis claims a "novel insight" but no theme has >1 supporting source.
- `check_m6(brief, sources)` — Methodology fabrication. Mock: flag if any keyword in `brief["keywords"]` claims "PRISMA" or "systematic review" but bibliography has <10 sources.

Update `check_m2` to:

```python
def check_m2(sources, verifier):
    findings = []
    inconclusive = False
    for s in sources:
        try:
            result = verifier.verify(s["citation"])
        except VerifierUnavailable:
            inconclusive = True
            continue
        if result == "NOT_FOUND":
            findings.append({"source_id": s["id"], "reason": "not found in citation corpus"})
    if findings:
        return {"mode": "M2", "verdict": "SUSPECTED", "findings": findings}
    if inconclusive:
        return {"mode": "M2", "verdict": "INSUFFICIENT_EVIDENCE", "findings": [{"reason": "verifier unavailable"}]}
    return {"mode": "M2", "verdict": "CLEAR", "findings": []}
```

### 3. Update `run_all`

Accept a `verifier` arg and dispatch all 7 modes.

### 4. Update the gate's verdict logic

Modes M1/M3/M5/M6 in INSUFFICIENT_EVIDENCE → FAIL (cannot override without rerun).
Modes M2/M4/M7 in INSUFFICIENT_EVIDENCE → can be acknowledged with logged override.

### 5. Fixture corpus

`mini-ars/tests/fixtures/citation_corpus.yaml` — 5 real-looking citations. Used by the MockVerifier in tests.

### 6. Tests

For each mode:
- CLEAR test
- SUSPECTED test
- INSUFFICIENT_EVIDENCE test (where applicable)

## Validation

```bash
python -c "
from solution.scripts.integrity_checks import run_all
from solution.scripts.verifiers import MockVerifier
v = MockVerifier(corpus=['real citation A', 'real citation B'])
# build brief/sources/synthesis; run_all returns list of mode_results
"
```

## Stretch

Implement a `CompositeVerifier` that takes a list of `CitationVerifier`s and queries them in order, falling through on VerifierUnavailable. This mirrors real ARS's S2 → OpenAlex → Crossref triangulation (v3.9).

## Definition of done

- Each mode has its own check function.
- The verifier interface is honoured.
- INSUFFICIENT_EVIDENCE is a real outcome, not a SUSPECTED-in-disguise.
- All tests pass.
