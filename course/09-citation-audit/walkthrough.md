# Walkthrough — The L3 audit in real ARS

Two files to read alongside.

## `shared/contracts/passport/claim_audit_result.schema.json`

This is the densest schema in the repo. Read its top-level `description`:

> Cross-field invariants INV-1..INV-18 are lint-enforced in scripts/check_claim_audit_consistency.py — JSON Schema cannot express the conditional matrix relating (judgment, audit_status, defect_stage, ref_retrieval_method).

Eighteen cross-field invariants. The schema cannot express them; a Python lint does. Read a few invariants in `scripts/check_claim_audit_consistency.py`:

- **INV-6**: `anchor_kind=none` → `anchor_value` must be the empty sentinel string.
- **INV-15**: every `scoped_manifest_id` in `claim_audit_results[]` must point at a manifest in `claim_intent_manifests[]`.
- **INV-16**: when `anchor_kind != none`, `anchor_value` must be non-empty after whitespace strip.

These are not arbitrary. Each was added because a real failure was caught by it.

## `academic-pipeline/agents/claim_ref_alignment_audit_agent.md`

Read the role definition + the §4 step-5 prompt template. Key features:

### The judge prompt (paraphrased)

> Given:
> - claim_text: the verbatim sentence from the draft
> - source_excerpt: the passage at the anchor (retrieved via WebSearch or paywall lookup)
>
> Judge: does the source_excerpt support the claim_text? Answer one of:
> - SUPPORTED — the excerpt explicitly supports the claim
> - UNSUPPORTED — the excerpt does not support the claim (active disagreement OR no mention)
> - AMBIGUOUS — the excerpt is related but doesn't decisively support
>
> If retrieval failed entirely: RETRIEVAL_FAILED.

### The 8-row finalizer matrix

The agent's `## Finalizer Matrix` table is 8 rows by ~5 columns. Each row says: given (judgment, ref_retrieval_method, anchor_kind, defect_stage), what annotation goes on the draft, and is it LOW-WARN, MED-WARN, or HIGH-WARN?

Notable rows:
- (UNSUPPORTED, *, *, *) → HIGH-WARN-CLAIM-NOT-SUPPORTED → formatter REFUSE
- (RETRIEVAL_FAILED, paywall_no_oa, *, *) → LOW-WARN (paywall is benign)
- (RETRIEVAL_FAILED, network_outage, *, *) → MED-WARN-AUDIT-TOOL-FAILURE
- (*, *, none, *) → HIGH-WARN-ANCHORLESS → formatter REFUSE

The matrix is how the agent disambiguates "the source doesn't support this" (HIGH-WARN, fix the claim) from "I couldn't fetch the source" (variable, depends on cause).

## `scripts/test_claim_audit_calibration.py`

The calibration runner. The 20-tuple gold set sits in `tests/v3.8/claim_audit/gold/`. Each tuple is:

```yaml
- claim_text: "Recent surveys show 30% fewer interactions..."
  ref_slug: patel2024
  anchor_kind: quote
  anchor_value: "weekly informal interactions decreased by 31%"
  source_text: "...full source excerpt..."
  gold_judgment: SUPPORTED
```

The runner:

1. Feeds each tuple through the audit agent's judge step.
2. Computes confusion matrix vs `gold_judgment`.
3. Reports FNR + FPR.
4. Fails CI if FNR > 0.15 or FPR > 0.10.

The audit ships off-by-default until a calibration run on the live model demonstrates the thresholds hold.

## What we keep

In `mini-ars`:
- Three-layer parser.
- Audit aggregate schema (simplified).
- Deterministic mock judge (overlap-based).
- 4-tuple fixture: one for each verdict.

In real ARS but not `mini-ars`:
- The 8-row finalizer matrix (we use a 4-row).
- 20-tuple gold set + calibration.
- WebSearch / paywall integration.
- Cross-manifest invariants (we don't have manifests yet — they're a deeper version of the schema in Module 10).
