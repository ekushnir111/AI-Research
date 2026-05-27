# Exercise — Build a resumeable Material Passport

## Goal

A working `passport.py` CLI that supports `init`, `commit-boundary`, `resume`, `show`, and `validate`, with append-only ledger semantics and double-resume rejection.

## Steps

### 1. Schema

`mini-ars/passport/schema.json` — minimal Schema 9 with:

```jsonc
{
  "schema_version": "9-mini",
  "verification_status": "UNVERIFIED",
  "reset_boundary": [
    {"kind": "boundary", "hash": "abc123def012", "generated_at": "...", "stage": 2, "next": 3, "session_marker": "sess-1"},
    {"kind": "resume", "consumes_hash": "abc123def012", "generated_at": "...", "session_marker": "sess-2"}
  ]
}
```

Use `oneOf` discriminator on `kind`.

### 2. Hash computation

```python
def compute_hash(entry: dict) -> str:
    canonical = dict(entry)
    canonical["hash"] = "0" * 12
    encoded = json.dumps(canonical, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()[:12]
```

### 3. CLI commands

- `init <path>` — create a fresh passport with empty ledger.
- `commit-boundary --passport <path> --stage <N> --next <N+1> --session-marker <name>` — append a `kind: boundary` entry; print the hash.
- `resume --passport <path> --hash <hash> --session-marker <name>` — find boundary; check no prior resume; append `kind: resume`; print next stage.
- `show --passport <path>` — print the ledger as a table.
- `validate --passport <path>` — run schema validation + cross-entry lints; exit non-zero on failure.

### 4. Locking

Use `fcntl.flock(LOCK_EX)` on POSIX. Hold the lock across read + check + append. Release only after fsync.

### 5. Tests

- `init` + `commit-boundary` → 1 entry; hash matches recomputed hash.
- `commit-boundary` twice → 2 distinct boundary entries with different hashes.
- `resume` on a boundary → appends `kind: resume` with matching `consumes_hash`.
- Double `resume` on the same hash → exit code 1, error message contains "already resumed".
- `validate` catches a `consumes_hash` pointing at a nonexistent boundary.
- Hash determinism: round-trip an entry, recompute hash, must match.

## Validation

```bash
python solution/passport/passport.py init /tmp/p.yaml
python solution/passport/passport.py commit-boundary --passport /tmp/p.yaml --stage 2 --next 3 --session-marker sess-1
# prints: hash=<12-hex>

python solution/passport/passport.py resume --passport /tmp/p.yaml --hash <12-hex> --session-marker sess-2
# prints: resumed; next stage=3

python solution/passport/passport.py resume --passport /tmp/p.yaml --hash <12-hex> --session-marker sess-3
# exits 1; "already resumed"
```

## Stretch

Add a `--dry-run` flag to `resume` that computes what would happen without modifying the passport. Useful for orchestrator integration in Module 13.

## Definition of done

- All commands round-trip correctly.
- Double-resume produces a clean error, not a crash.
- Concurrent writes (simulate with a second process) don't corrupt the ledger.
- Hash is deterministic across runs.
