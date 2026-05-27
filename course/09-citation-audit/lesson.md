# Module 09 — Three-Layer Citation Emission + L3 Claim-Ref Alignment Audit

> Time: ~4 hours. Goal: implement the v3.7.3 three-layer citation format and the v3.8 L3 audit that judges whether a cited source actually supports the claim.

## The L3 gap

L3 stands for **claim faithfulness** — does the cited source actually support the claim made of it? ARS gradually closed this gap across three releases:

- **v3.7.1** — two-layer citation: `<!--ref:slug-->` after each citation, so the source is machine-identifiable.
- **v3.7.3** — three-layer citation: adds `<!--anchor:<kind>:<value>-->` so the *passage in the source* is identifiable, not just the source.
- **v3.8** — the audit gate: an LLM-as-judge that fetches the source at the anchor and judges support.

The external motivation, from the README:

> [Zhao et al.](https://arxiv.org/abs/2605.07723) (2026-05) audited 111M references across 2.5M papers on arXiv, bioRxiv, SSRN, and PMC. Their conservative estimate is 146,932 hallucinated citations for 2025 alone, with an observed mid-2024 inflection.

The L3 audit is the architectural response.

## What three-layer emission looks like

A paragraph in the draft, after the v3.7.3 finalizer pass, looks like this:

```markdown
Recent surveys show that early-career engineers in fully-remote teams report 30% fewer informal mentorship interactions per week than their in-office counterparts <!--ref:patel2024--><!--anchor:quote:"weekly informal interactions decreased by 31% in remote cohorts"-->.
```

Three layers:

1. **Surface** — the prose claim ("30% fewer informal mentorship interactions").
2. **Ref** — `<!--ref:patel2024-->` — which source in the bibliography this claim points at.
3. **Anchor** — `<!--anchor:quote:"weekly informal interactions decreased by 31%..."-->` — which passage in that source.

The anchor `kind` can be `quote`, `page`, `section`, `paragraph`, or `none`. Quote anchors are capped at 25 words. URL-encoding of the value is required.

The v3.7.3 finalizer in `pipeline_orchestrator_agent` has a precedence-zero NO-LOCATOR check: any citation lacking an anchor is annotated `[UNVERIFIED CITATION — NO QUOTE OR PAGE LOCATOR]` and the formatter's terminal hard gate refuses the document.

## The audit (v3.8)

When `ARS_CLAIM_AUDIT=1`, the orchestrator dispatches `claim_ref_alignment_audit_agent` at the Stage 4 → Stage 5 boundary:

```mermaid
flowchart LR
    Draft["Draft with three-layer<br/>citations"]
    Sample["Sample N citations<br/>(per claim_audit_protocol)"]
    Fetch["Fetch source at anchor"]
    Judge["LLM-as-judge:<br/>does source support claim?"]
    Verdict["judgment: SUPPORTED |<br/>UNSUPPORTED | AMBIGUOUS |<br/>RETRIEVAL_FAILED"]
    Aggregate["Aggregate into<br/>claim_audit_results[]"]
    Gate["Formatter REFUSE rules 6-10:<br/>HIGH-WARN classes block output"]

    Draft --> Sample --> Fetch --> Judge --> Verdict --> Aggregate --> Gate
```

Each audit result has a structured verdict from `shared/contracts/passport/claim_audit_result.schema.json`:

| Judgment | Meaning |
|---|---|
| SUPPORTED | The cited passage supports the claim |
| UNSUPPORTED | The passage does not support the claim (HIGH-WARN) |
| AMBIGUOUS | The passage is related but doesn't clearly support (LOW-WARN) |
| RETRIEVAL_FAILED | Could not fetch the anchor (degradation) |

Plus 5 HIGH-WARN classes that gate-refuse output:
- CLAIM-NOT-SUPPORTED
- NEGATIVE-CONSTRAINT-VIOLATION
- FABRICATED-REFERENCE
- ANCHORLESS
- CONSTRAINT-VIOLATION-UNCITED

## Calibration matters

The L3 audit is an LLM-as-judge. LLMs are noisy. ARS ships a **calibration runner** (`scripts/test_claim_audit_calibration.py`) with a 20-tuple gold set and acceptance thresholds:

- FNR < 0.15 (false negative rate — missed actual hallucinations)
- FPR < 0.10 (false positive rate — flagged real citations)

The audit is opt-in (`ARS_CLAIM_AUDIT=1`) until the calibration evidence justifies on-by-default. This is the architectural pattern: **honesty primitives ship with calibration data**. Without a gold set, an LLM-as-judge is theater. With one, you can quantify the trade-off and ship.

## What you'll build

- A three-layer citation parser: extract `(claim_text, ref_slug, anchor_kind, anchor_value)` tuples from a Markdown draft.
- A `claim_audit_result.schema.json` modeled on (but simpler than) the real one.
- A deterministic LLM-as-judge stub that returns one of {SUPPORTED, UNSUPPORTED, AMBIGUOUS, RETRIEVAL_FAILED} given a (claim, source_text) pair — keyword-overlap based for testability.
- A fixture corpus: 4 (claim, source) pairs covering all four verdicts.
- The audit pipeline glue: extract → fetch → judge → emit aggregate → check HIGH-WARN gate.

## Common pitfalls

- **Treating anchors as optional.** They aren't — `[UNVERIFIED CITATION]` is a hard-gate refusal. Build anchor emission into the agent prompt; don't treat it as a post-process.
- **Mocking the audit with the same LLM that wrote the claim.** Same-source hallucination strikes again. The judge must be epistemically independent — different prompt, different model if you can afford it, ideally different training corpus.
- **Acceptance thresholds in production without calibration data.** "We think the audit catches >85% of hallucinations" is hand-waving. Ship a gold set, run the calibration, publish the numbers.
- **Conflating ANCHORLESS with UNSUPPORTED.** They're separate HIGH-WARN classes for a reason. ANCHORLESS = "couldn't even try"; UNSUPPORTED = "tried and the source doesn't say that." The recovery paths differ.
