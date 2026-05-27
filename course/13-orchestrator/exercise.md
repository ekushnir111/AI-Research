# Exercise — Build the 3-stage orchestrator

## Goal

`mini-ars/orchestrator/orchestrator.py` — a state machine that drives RESEARCH → WRITE → INTEGRITY → FINALIZE, with passport ledger entries on every transition, retry budget, and resume.

## Steps

### 1. Intent detection

`mini-ars/orchestrator/intent.py:detect_entry_stage(user_input: str) -> str`:

- Regex over the input.
- Returns one of `"RESEARCH"`, `"WRITE"`, `"INTEGRITY"`, `"FINALIZE"`, `"RESUME"`.
- Special case: `"resume_from_passport=<12-hex>"` → `"RESUME"`.

### 2. Dispatcher

`mini-ars/orchestrator/orchestrator.py:Orchestrator` class:

- `.run(topic: str, out_dir: Path, passport: Path) -> str` — runs the full state machine.
- `.resume(passport: Path, hash: str) -> str` — resumes from a boundary.
- Internal helpers: `_run_research`, `_run_write`, `_run_integrity`, `_run_finalize`.

Each `_run_*` returns a dict with `status: "ok" | "fail"` and any payload.

### 3. State transitions

Order:
1. `_run_research` writes phase1 (call topic_scoper).
2. `_run_write` writes phase2 + phase3 (bibliography_strategist + synthesist).
3. `_run_integrity` runs the 7-mode checklist + waits for `ACK`.
4. `_run_finalize` stamps `verification_status: VERIFIED`.

After each: append a passport boundary entry (Module 10).

### 4. Retry budget

If `_run_integrity` returns FAIL, the orchestrator re-runs `_run_write` (max 3 attempts). On exhaustion, write `RETRY_EXHAUSTED` to the passport and exit non-zero.

### 5. Resume

`resume(passport, hash)`:

1. Acquire lock (use the Module 10 helper).
2. Find boundary; check no prior resume.
3. Append resume entry.
4. Print "Resume Acknowledged" block.
5. Resume execution from `boundary.next` stage.

### 6. CLI

```bash
python orchestrator/orchestrator.py run \
    --topic "remote mentorship of early-career engineers" \
    --out  /tmp/run \
    --passport /tmp/passport.yaml

python orchestrator/orchestrator.py resume \
    --hash abc123def012 \
    --passport /tmp/passport.yaml \
    --out /tmp/run
```

### 7. Tests

- Happy path: RESEARCH → WRITE → INTEGRITY → ACK → FINALIZE → passport has 4 boundary entries.
- Forced FAIL on integrity → 1 retry → success → passport records the retry.
- 3 forced FAILs → RETRY_EXHAUSTED in passport.
- Resume from mid-run boundary → continues at the right stage.
- Double-resume → refused (Module 10 invariant).

## Validation

```bash
python solution/orchestrator/orchestrator.py run \
    --topic "AI in code review" \
    --out /tmp/orch-run \
    --passport /tmp/orch-passport.yaml
# → prints stage transitions
# → final verdict: VERIFIED
```

## Stretch

Add the `--dry-run` flag that prints the dispatch plan without executing. Useful for verifying intent detection without burning a real run.

## Definition of done

- The state machine runs end-to-end on a fixture topic.
- Each transition is recorded in the passport.
- Forced failures trigger retries.
- Resume works.
- All tests pass.
