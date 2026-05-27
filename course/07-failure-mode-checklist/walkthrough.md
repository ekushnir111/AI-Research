# Walkthrough — `ai_research_failure_modes.md` and the 5-type citation taxonomy

Two files to read with this module.

## File 1: `academic-pipeline/references/ai_research_failure_modes.md`

This is the canonical statement. Skim the whole file. Pay attention to:

- The **canonical order** (M1 → M7) — it's not a priority order, it's the order claims appear in the workflow. M1 is "code", M2 is "citations" (they appear earliest), then M3 (results), M4 (shortcuts), M5 (interpretation), M6 (methods), M7 (frame).
- The **detection-strategy table** — each mode has a column for *when to check* (stage), *who checks* (agent), and *what passes* (verdict criteria).
- The **escalation rules** — Modes 1/3/5/6 in INSUFFICIENT_EVIDENCE block advancement; Modes 2/4/7 in INSUFFICIENT_EVIDENCE can advance with logged override.

## File 2: `academic-pipeline/agents/integrity_verification_agent.md`

The actual agent prompt. Lines 35-65 lay out the 5-type citation taxonomy:

| Type | Code | Freq. | Description | Detection Strategy |
|---|---|---|---|---|
| Total Fabrication | TF | ~28% | Entire paper doesn't exist | WebSearch title + author; no results = TF |
| Plausible Author/Conference | PAC | ~23% | Real scholars attributed to fake papers | Verify author's actual publication list |
| Incomplete Hallucination | IH | ~19% | Missing verifiable details (no DOI) | Flag any reference lacking DOI + volume + pages |
| Partial Hallucination | PH | ~18% | Mashup of real elements from different sources | Cross-verify ALL metadata against ONE source |
| Subtle Hallucination | SH | ~12% | Minor distortions (wrong year, swapped venue) | Compare each field individually against publisher page |

Then the **Compound Deception Patterns** (76% of TF cases) — patterns that combine multiple types:

- Author Spoofing (PAC+TF)
- Venue Exploitation (PH+PAC)
- Mashup Fabrication (PH)
- Temporal Masking (SH)
- DOI Misdirection (real DOI resolving to unrelated paper)

## The Lin et al. (2020) case study (lines 80-110)

Read this carefully. It's a real-world Mashup Fabrication that *escaped 3 rounds of integrity checking in the project's own paper*. The author put it in the prompt as a worked example because:

1. The mashup was semantically coherent (the AI couldn't smell the fabrication).
2. The author surnames were real and active in the field.
3. The venue (Springer) was real.
4. The book title sounded plausible.

Only verifying each metadata field against the *same* publisher page caught it. That's the "Cross-verify ALL metadata against ONE source" rule — each field individually correct doesn't mean the combination is real.

This is the architectural lesson: **honesty primitives come from real failures**. The Lin et al. case generated the rule "verify all fields against one source," which was then encoded as a detection step in the agent prompt and a lint in `scripts/check_claim_audit_consistency.py`.

## File 3 (skim): `scripts/semantic_scholar_client.py`

The pluggable verifier in production. ~250 lines. Skim:

- `class SemanticScholarUnavailable(Exception)` — the degradation signal.
- `class SemanticScholarClient` — the API wrapper. Has `throttle`, `outage_latch`, `reset_outage_latch()`.
- Throttle is 1 req/s (drops to 0.1s when `S2_API_KEY` is set).

The lesson: this client never directly emits "SUSPECTED" — it emits FOUND / NOT_FOUND / `SemanticScholarUnavailable`. The gate consumes those and decides the verdict. Separation of concerns: the client knows about HTTP; the gate knows about verdicts.

## What we keep, what we skip

We keep:
- The 7-mode taxonomy structure.
- Pluggable verifier.
- INSUFFICIENT_EVIDENCE as a halting state.

We skip:
- Live API verification (out of scope for Module 07; Module 09 mock-wires it).
- Cross-model spot-check.
- Full compound-deception detection (M2 in `mini-ars` is single-field; Module 09 adds multi-field).
