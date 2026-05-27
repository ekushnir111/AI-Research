# Exercise — Insert an integrity gate

## Goal

A gate that runs M2 + M4 + M7 against the Module 05 pipeline output, emits a structured `integrity_report.md`, and refuses to advance the pipeline without explicit `ACK`.

## Steps

### 1. Define the integrity report schema

`mini-ars/contracts/integrity_report.schema.json` — a dict with:

```jsonc
{
  "pipeline_root": "<path>",
  "verdict": "PASS|FAIL|OVERRIDDEN",
  "mode_results": [
    {"mode": "M2", "verdict": "CLEAR|SUSPECTED|INSUFFICIENT_EVIDENCE", "findings": [...]},
    ...
  ],
  "overrides": [
    {"mode": "M2", "rationale": "...", "user": "...", "at": "..."}
  ],
  "acknowledged_at": "<ISO 8601 or null>",
  "acknowledged_by": "<string or null>"
}
```

### 2. Implement three checks

In `mini-ars/scripts/integrity_checks.py`:

- `check_m2(brief, sources)` — Hallucinated citation. For now, flag any source whose `citation` field contains `<<unverified>>` or `[FAKE]`, or where the citation doesn't start with a capital letter.
- `check_m4(brief, sources, synthesis)` — Shortcut reliance. Flag if all sources are non-tier-1 (no peer-reviewed top-venue source supporting the synthesis).
- `check_m7(brief, sources, synthesis)` — Frame-lock. Flag if all 3 candidate research questions in the brief lead to themes from the same single source.

### 3. Build the gate CLI

`mini-ars/scripts/integrity_gate.py` with three sub-commands:

- `run --pipeline <dir>` — runs all checks, writes `integrity_report.yaml` next to the pipeline output. Prints the verdict to stdout.
- `ack --report <path>` — sets `acknowledged_at` + `acknowledged_by` (from `$USER`), saves the report. Exits 0 if PASS or OVERRIDDEN, else 1.
- `override --report <path> --mode <M> --rationale <text>` — adds an override entry. Recomputes verdict.

### 4. Add a "halt unless acknowledged" check in the dispatcher

Modify (or copy) `mini-ars/scripts/run_pipeline.py` so that after Phase 3 it:

1. Invokes `integrity_gate.run`.
2. Refuses to advance to the "finalize" step (a no-op for now) unless `integrity_report.yaml`'s `acknowledged_at` is set.

### 5. Write fixtures and tests

In `mini-ars/tests/`:

- `test_integrity_gate_passes.py` — clean pipeline output → CLEAR on all modes → PASS verdict.
- `test_integrity_gate_catches_m2.py` — inject a source with `<<unverified>>` → M2 SUSPECTED → FAIL.
- `test_integrity_gate_catches_m4.py` — all sources tier 3+ → M4 SUSPECTED → FAIL.
- `test_integrity_gate_override.py` — FAIL → override → OVERRIDDEN.
- `test_integrity_gate_halts_without_ack.py` — PASS but no ACK → dispatcher exits 1.

## Validation

```bash
python solution/scripts/integrity_gate.py run --pipeline /tmp/pl-run
# → writes /tmp/pl-run/integrity_report.yaml; prints PASS

python solution/scripts/integrity_gate.py ack --report /tmp/pl-run/integrity_report.yaml
# → updates acknowledged_at; exits 0
```

## Stretch

Add a `--verbose` flag that prints each finding with the offending citation/source. The user should be able to *see* what triggered each SUSPECTED, not just read a verdict.

## Definition of done

- All 5 tests pass.
- `integrity_report.yaml` validates against the schema.
- The dispatcher actually halts when ACK is absent (try removing the ACK line and watching it exit 1).
- You can articulate why acknowledgment is the friction the architecture wants.
