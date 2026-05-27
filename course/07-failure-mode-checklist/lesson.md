# Module 07 — The Full 7-Mode Failure Checklist

> Time: ~3 hours. Goal: extend Module 06's 3-mode gate to all 7 modes, with the citation lookup (M2) wired to a pluggable verifier.

## Why this taxonomy?

The 7 failure modes are not a guess. They come from Lu et al. (2026, *Nature* 651:914-919), which built **The AI Scientist** — the first fully autonomous AI research system to publish a paper through blind peer review at ICLR. The paper's Limitations section enumerates the failure modes any fully-autonomous AI research pipeline inherits. ARS treats those modes as a checklist.

`academic-pipeline/references/ai_research_failure_modes.md` is the canonical statement. Read it; it's about 200 lines and worth your time.

| Mode | Pattern | Real-world example |
|---|---|---|
| **M1** | Implementation bug passing AI self-review | Tests passed locally, broke in prod migration |
| **M2** | Hallucinated citation | "Smith et al. (2024) showed X" — Smith never wrote it |
| **M3** | Hallucinated experimental result | "ROC AUC = 0.89 on held-out set" — model never ran on held-out set |
| **M4** | Shortcut reliance | Synthesis built on Wikipedia + ChatGPT outputs |
| **M5** | Implementation bug reframed as novel insight | Off-by-one error described as "interesting threshold behavior" |
| **M6** | Methodology fabrication | "We used PRISMA 2020" — but didn't follow the protocol |
| **M7** | Frame-lock at early pipeline stage | DA never asks if the RQ premise is wrong |

## Each mode has a detection strategy

The taxonomy is useful because each mode has a *separate* detection strategy. Not one universal "is this hallucinated?" check.

### M1 — Implementation bug detection
Run the code in a second environment. If results differ, M1 is SUSPECTED. ARS uses cross-tool execution; for `mini-ars` we'll mock this with a "do two adapters agree?" check.

### M2 — Citation hallucination
This is the most well-developed in ARS. Five sub-types (TF / PAC / IH / PH / SH) per `integrity_verification_agent.md:35-65`. Detection: WebSearch / Semantic Scholar lookup of every reference. We'll implement a pluggable `verifier` interface; the default mocks the lookup.

### M3 — Result hallucination
"Did the experiment actually produce this number?" Detection requires comparing claimed results to a reproducibility artifact (the `repro_lock` in real ARS). We mock with a placeholder check.

### M4 — Shortcut reliance
"Are you leaning on weak sources?" Detection: source-tier audit. Carried over from Module 06.

### M5 — Bug-as-insight reframing
"Does the claimed insight match the methodology?" Detection: comparing the Discussion's claims to the Methods section. Hard to do mechanically; mostly relies on the LLM-as-judge with a calibrated prompt. We'll stub it.

### M6 — Methodology fabrication
"Does the claimed protocol match the actual execution?" Detection: PRISMA-like checklists. For `mini-ars`, we check for protocol-name claims without supporting evidence.

### M7 — Frame-lock
"Did the DA ever attack a premise?" Detection: scan the synthesis for hedges + the candidate-question set for diversity of viewpoint. We carry over from Module 06.

## The pluggable verifier pattern

For M2, the detection is "look up the citation somewhere external." That somewhere is pluggable:

```python
class CitationVerifier(Protocol):
    def verify(self, citation: str) -> str:  # returns FOUND / NOT_FOUND / RATE_LIMITED
        ...
```

Real implementations:

- `SemanticScholarVerifier` — POSTs to api.semanticscholar.org
- `OpenAlexVerifier` — POSTs to api.openalex.org
- `CrossrefVerifier` — POSTs to api.crossref.org

In `mini-ars` we ship a `MockVerifier` with a fixture corpus + a `RealSemanticScholarVerifier` stub students can wire up. The gate accepts any conforming verifier.

This is the real ARS pattern — `scripts/semantic_scholar_client.py:1-50` exposes a `SemanticScholarUnavailable` exception and a `reset_outage_latch()` so the rest of the pipeline doesn't care which API is up. Pluggable verifier = degradation tolerance.

## The "Difficult to Verify" anti-pattern

`integrity_verification_agent.md:14-15`:

> "Difficult to verify" is NOT an acceptable verdict. Every reference must reach VERIFIED or NOT_FOUND.

This is non-obvious and important. If a check returns "I couldn't tell," the architecture has lost the property that gates filter. The rule: every check produces CLEAR / SUSPECTED / INSUFFICIENT_EVIDENCE — and INSUFFICIENT_EVIDENCE is a *halting state*, not a passing state. You either find evidence or you mark the artifact incomplete.

## Cross-checking similar references

Bullet 4 of the Anti-Hallucination Mandate:

> 4. **Cross-check similar references**: When multiple references share authors or similar titles (e.g., "Lin et al. 2020" and "Hou et al. 2020" both about Taiwan QA), explicitly verify each is a distinct, real publication — not a hallucinated mashup.

This catches the **Mashup Fabrication** type (PH, ~18% of hallucinations). A mashup blends real elements from different sources into one fake reference. Detection: when two citations share author surnames or topic keywords, treat their independence as suspect and verify each separately.

We'll implement this in Module 09 (citation audit) — for Module 07 the M2 check is at the "is this string in the corpus?" level.

## Common pitfalls

- **Implementing all 7 modes with the same logic.** They're 7 different problems. Each gets its own check function.
- **Treating INSUFFICIENT_EVIDENCE as PASS.** "I couldn't verify" → "looks fine." Don't.
- **Hardcoding the verifier.** A non-pluggable verifier kills your ability to swap APIs or degrade gracefully.
- **No fixture corpus for M2.** Without a fixture corpus, the test relies on a live API and becomes flaky. Build the corpus first.

## What you'll build

- `mini-ars/scripts/verifiers.py` — `CitationVerifier` Protocol + `MockVerifier`.
- `mini-ars/scripts/integrity_checks.py` — extend M2 to use the verifier; add M1, M3, M5, M6.
- A 5-source fixture corpus (`mini-ars/tests/fixtures/citation_corpus.yaml`).
- Tests: each mode independently verifies its CLEAR + SUSPECTED + INSUFFICIENT_EVIDENCE paths.
