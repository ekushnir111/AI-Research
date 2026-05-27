# Module 10 — The Material Passport (State Across Sessions)

> Time: ~3 hours. Goal: implement a tiny Material Passport with an append-only ledger that supports `resume_from_passport=<hash>` semantics.

## The single state object

Every stage in ARS writes some artifact. But the *cross-stage* state — what the orchestrator needs to know to resume work — lives in one file: `passport.yaml`. This is the **Material Passport** (Schema 9 in `shared/handoff_schemas.md`).

Key invariants:

1. **One passport per project**, not per session.
2. **Append-only ledger.** Adding entries is fine; rewriting history is not.
3. **Resumable.** A fresh Claude Code session can load the passport and continue from where the previous session left off.

The architectural pay-off:

- A 2-hour pipeline can span multiple Claude sessions without losing state.
- A failed run can be debugged from the passport without replaying.
- Compliance audits (collaboration depth, override log, claim audits) all live in one inspectable file.

## What lives in a passport

From `shared/contracts/passport/` — the optional / required pieces:

```yaml
# Required
verification_status: UNVERIFIED  # → SUSPECTED → VERIFIED
data_access_level: redacted
schema_version: "9"

# Optional input port (Module 11)
literature_corpus:
  - citation_key: "patel2024"
    family: "Patel"
    year: 2024
    ...

# Optional, populated by claim audit (Module 09)
claim_audit_results:
  - claim_id: C-001
    ref_slug: patel2024
    judgment: SUPPORTED
    ...

# Append-only ledger of reset boundaries (this module)
reset_boundary:
  - kind: boundary
    hash: a3f2b7c9d0e1
    generated_at: "2026-04-23T14:00:00Z"
    stage: 2
    next: 3
    pending_decision: null
    session_marker: sess-42

  - kind: resume
    consumes_hash: a3f2b7c9d0e1
    generated_at: "2026-04-23T16:00:00Z"
    session_marker: sess-43

# Optional reproducibility lock
repro_lock: null     # honest opt-out, OR populated block
```

The ledger is the resume mechanism. Every `kind: boundary` entry can be consumed by exactly one `kind: resume` entry. Double-resume is detected and refused.

## How the hash is computed

`academic-pipeline/references/passport_as_reset_boundary.md` specifies:

> JSON Canonical Form (RFC 8785) + SHA-256, truncated to 12 hex chars. The hash is computed over the boundary entry's own contents — but with the `hash` field itself replaced by a canonical placeholder during computation, so the hash is self-referential without circular dependency.

In Python:

```python
def compute_hash(entry: dict) -> str:
    canonical = dict(entry)
    canonical["hash"] = "0" * 12  # placeholder
    encoded = json.dumps(canonical, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode()).hexdigest()[:12]
```

The canonical-placeholder trick is the architectural detail. Without it, hashing the entry would be circular (the hash depends on itself).

## Concurrency

Real ARS uses `fcntl.flock` with a 60-second timeout to serialize passport writes across processes. The contract: hold the lock across (read ledger) + (check no prior resume) + (append entry) + (durable to disk).

For `mini-ars` we use file locking via `fcntl` on POSIX or a simple advisory `.lock` file on non-POSIX. Same shape, simpler implementation.

## Resume semantics

When a fresh session sees `resume_from_passport=a3f2b7c9d0e1`:

1. Acquire the passport lock.
2. Parse the hash; validate format `^[0-9a-f]{12}$`.
3. Find the `kind: boundary` entry with matching `hash`.
4. Check no later `kind: resume` entry has `consumes_hash == a3f2b7c9d0e1`. If one does → hard error: "already resumed."
5. Append a `kind: resume` entry.
6. Resume execution from `boundary.next` stage (or use CLI override).
7. Release the lock.

The "already resumed" check is what prevents divergent session histories. If two people simultaneously resumed the same boundary, you'd have two competing forks of the pipeline. The check + lock prevent it.

## Common pitfalls

- **Mutating ledger entries instead of appending.** Append-only is the invariant. If you need to change the past, you append a *new* entry that supersedes it.
- **Hash without canonical encoding.** `json.dumps(d)` is non-deterministic by default. Use `sort_keys=True, separators=(",", ":")` so the same dict always produces the same hash.
- **Forgetting the lock.** Concurrent writes silently corrupt YAML. Lock or live with debugging marathons.
- **Storing user input in the passport.** The passport is *project state*, not session transcripts. Each stage's artifacts go in `phaseN_*/`; the passport tracks *which artifacts exist and what state they're in*.

## What you'll build

- `mini-ars/passport/schema.json` — Schema 9 mini-version.
- `mini-ars/passport/passport.py` — CLI: `init`, `commit-boundary --stage=N --next=N+1`, `resume --hash=...`, `show`, `validate`.
- Hash computation utility.
- File locking.
- Tests: round-trip emit + resume; double-resume rejected; concurrent-write safety.
