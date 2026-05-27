# Walkthrough — `passport_as_reset_boundary.md` and `reset_ledger_entry.schema.json`

Two files to read.

## `academic-pipeline/references/passport_as_reset_boundary.md`

The protocol spec. Key sections:

### "When does a boundary entry get emitted?"

Only at FULL checkpoints (per the pipeline state machine), when `ARS_PASSPORT_RESET=1` is set. The flag-gate is to keep the ledger from accumulating every micro-checkpoint.

### "What guarantees does the boundary entry give?"

- A unique hash identifying the checkpoint state.
- A `next` stage telling a resuming session where to pick up.
- A `pending_decision` field — null if the user has already chosen a branch, or a structured option list if the next move requires user input.

### "The `resume_from_passport` mode contract"

The four steps:

1. Acquire passport lock.
2. Locate boundary by hash.
3. Check no prior resume.
4. Append resume entry + execute.

The protocol is explicit: each of those steps must hold the lock, and the lock must be released only after the append is durable.

### "What if the same hash is resumed twice?"

> Hard error: "Passport hash `<hash>` was already resumed at `<consume generated_at>`. Cannot resume twice." This prevents double-resume and diverging session histories.

The reason for the strict prohibition: two simultaneous resumes from the same boundary would each think they were the canonical continuation. The ledger forks. Cross-session audits become impossible. ARS treats this as a hard architectural invariant.

## `shared/contracts/passport/reset_ledger_entry.schema.json`

The JSON Schema for ledger entries. Key features:

- **`kind`** is `enum: ["boundary", "resume"]` — discriminator.
- **`hash`** is `pattern: ^[0-9a-f]{12}$`.
- **`generated_at`** is `format: date-time` — RFC 3339.
- **`consumes_hash`** is required on `kind: resume`, forbidden on `kind: boundary` — conditional shape enforced via `oneOf` branches.

The `oneOf` discriminator pattern is one of the few cases where JSON Schema *does* express conditional logic well. Worth studying.

## `scripts/check_passport_reset_contract.py`

The lint that catches cross-entry violations:

- Every `consumes_hash` in a `kind: resume` must match a real `hash` in a `kind: boundary` entry.
- No `consumes_hash` may appear in more than one `resume` entry.
- Boundary entries must be chronologically ordered by `generated_at`.

These are the kinds of invariants that JSON Schema can't express, but a 50-line lint can.

## What `mini-ars` includes vs skips

Includes:
- The minimal schema (boundary + resume).
- Hash computation with canonical placeholder.
- File locking on POSIX.
- The double-resume check.

Skips:
- `pending_decision` branching (which option did the user pick?).
- `kind` extensibility (real ARS has 5 kinds; we ship 2).
- `compliance_history`, `collaboration_depth_history`, `claim_audit_results` aggregates (those would each be a full module).
- The integration with `pipeline_orchestrator_agent` (Module 13).
