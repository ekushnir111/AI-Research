#!/usr/bin/env python3
"""passport.py — Module 10 Material Passport CLI.

Subcommands:
  init             create a fresh passport at the given path
  commit-boundary  append a kind=boundary entry
  resume           append a kind=resume entry (refuses double-resume)
  show             print the ledger
  validate         schema + cross-entry lints

The hash is SHA-256-of-JSON-Canonical-Form truncated to 12 hex chars, with
the hash field replaced by a canonical placeholder during computation.
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
SCHEMA_PATH = HERE / "schema.json"

HASH_PLACEHOLDER = "0" * 12


# -- helpers ---------------------------------------------------------------

def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _load(path: Path) -> dict:
    return yaml.safe_load(path.read_text()) or {}


def _save(path: Path, data: dict) -> None:
    path.write_text(yaml.safe_dump(data, sort_keys=False))


@contextlib.contextmanager
def _locked(path: Path):
    """Hold an exclusive flock across read/modify/write."""
    try:
        import fcntl
    except ImportError:  # pragma: no cover
        # Non-POSIX fallback: best-effort lock file
        lock_path = path.with_suffix(path.suffix + ".lock")
        lock_path.touch(exist_ok=True)
        yield
        return
    with path.open("r+") as fh:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fh.flush()
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)


def _validate(passport: dict) -> None:
    schema = json.loads(SCHEMA_PATH.read_text())
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(passport)


def _cross_entry_lints(passport: dict) -> list[str]:
    errs = []
    ledger = passport.get("reset_boundary", [])
    boundary_hashes = {e["hash"] for e in ledger if e["kind"] == "boundary"}
    consumed: dict[str, int] = {}
    for i, e in enumerate(ledger):
        if e["kind"] == "resume":
            ch = e["consumes_hash"]
            if ch not in boundary_hashes:
                errs.append(f"entry {i}: consumes_hash {ch!r} does not match any boundary")
            consumed.setdefault(ch, 0)
            consumed[ch] += 1
    for h, n in consumed.items():
        if n > 1:
            errs.append(f"hash {h!r} consumed by {n} resume entries (must be exactly 1)")
    # Chronological ordering
    times = [e["generated_at"] for e in ledger]
    if times != sorted(times):
        errs.append("reset_boundary entries are not in chronological order")
    return errs


def compute_hash(entry: dict) -> str:
    canonical = dict(entry)
    canonical["hash"] = HASH_PLACEHOLDER
    encoded = json.dumps(canonical, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()[:12]


# -- commands --------------------------------------------------------------

def cmd_init(args) -> int:
    path = Path(args.path)
    if path.exists():
        print(f"REFUSED: {path} already exists")
        return 1
    passport = {
        "schema_version": "9-mini",
        "verification_status": "UNVERIFIED",
        "reset_boundary": [],
    }
    _validate(passport)
    _save(path, passport)
    print(f"created: {path}")
    return 0


def cmd_commit_boundary(args) -> int:
    path = Path(args.passport)
    with _locked(path):
        passport = _load(path)
        entry = {
            "kind": "boundary",
            "hash": HASH_PLACEHOLDER,
            "generated_at": _now(),
            "stage": args.stage,
            "next": args.next,
            "session_marker": args.session_marker,
        }
        entry["hash"] = compute_hash(entry)
        passport["reset_boundary"].append(entry)
        _validate(passport)
        errors = _cross_entry_lints(passport)
        if errors:
            print(f"REFUSED: invariant violations: {errors}")
            return 1
        _save(path, passport)
    print(f"hash={entry['hash']}")
    return 0


def cmd_resume(args) -> int:
    path = Path(args.passport)
    with _locked(path):
        passport = _load(path)
        ledger = passport.get("reset_boundary", [])
        boundary = next((e for e in ledger if e["kind"] == "boundary" and e["hash"] == args.hash), None)
        if boundary is None:
            print(f"REFUSED: no boundary with hash={args.hash}")
            return 1
        prior_resume = next(
            (e for e in ledger if e["kind"] == "resume" and e["consumes_hash"] == args.hash),
            None,
        )
        if prior_resume is not None:
            print(
                f"REFUSED: hash {args.hash} was already resumed at "
                f"{prior_resume['generated_at']}; cannot resume twice"
            )
            return 1
        if args.dry_run:
            print(f"dry-run: would resume hash={args.hash} → next stage={boundary['next']}")
            return 0
        resume_entry = {
            "kind": "resume",
            "consumes_hash": args.hash,
            "generated_at": _now(),
            "session_marker": args.session_marker,
        }
        passport["reset_boundary"].append(resume_entry)
        _validate(passport)
        errors = _cross_entry_lints(passport)
        if errors:
            print(f"REFUSED: invariant violations: {errors}")
            return 1
        _save(path, passport)
    print(f"resumed; next stage={boundary['next']}")
    return 0


def cmd_show(args) -> int:
    passport = _load(Path(args.passport))
    print(f"verification_status: {passport.get('verification_status')}")
    print(f"ledger entries: {len(passport.get('reset_boundary', []))}")
    for e in passport.get("reset_boundary", []):
        if e["kind"] == "boundary":
            print(f"  boundary  hash={e['hash']}  stage={e['stage']} → next={e['next']}  ({e['session_marker']})  {e['generated_at']}")
        else:
            print(f"  resume    consumes={e['consumes_hash']}  ({e['session_marker']})  {e['generated_at']}")
    return 0


def cmd_validate(args) -> int:
    passport = _load(Path(args.passport))
    try:
        _validate(passport)
    except Exception as e:  # noqa: BLE001
        print(f"SCHEMA ERROR: {e}")
        return 1
    errors = _cross_entry_lints(passport)
    if errors:
        for err in errors:
            print(f"CROSS-ENTRY ERROR: {err}")
        return 1
    print("OK")
    return 0


# -- entry point -----------------------------------------------------------

def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    s_init = sub.add_parser("init")
    s_init.add_argument("path")
    s_init.set_defaults(func=cmd_init)

    s_cb = sub.add_parser("commit-boundary")
    s_cb.add_argument("--passport", required=True)
    s_cb.add_argument("--stage", required=True, type=int)
    s_cb.add_argument("--next", required=True, type=int)
    s_cb.add_argument("--session-marker", required=True)
    s_cb.set_defaults(func=cmd_commit_boundary)

    s_r = sub.add_parser("resume")
    s_r.add_argument("--passport", required=True)
    s_r.add_argument("--hash", required=True)
    s_r.add_argument("--session-marker", required=True)
    s_r.add_argument("--dry-run", action="store_true")
    s_r.set_defaults(func=cmd_resume)

    s_show = sub.add_parser("show")
    s_show.add_argument("--passport", required=True)
    s_show.set_defaults(func=cmd_show)

    s_v = sub.add_parser("validate")
    s_v.add_argument("--passport", required=True)
    s_v.set_defaults(func=cmd_validate)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
