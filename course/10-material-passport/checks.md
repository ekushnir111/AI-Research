# Quick checks — Module 10

## 1. Why is the ledger append-only?

<details>
<summary>Answer</summary>

Audit integrity. If the ledger could be rewritten, no claim about "what state the project was in at time T" would be verifiable. Append-only means every state transition is preserved as a separate entry. The cost is disk space (cheap) and a small read-side step (filter to current state). The payoff is that any auditor can replay history. Real ARS uses this for the post-publication audit that found 21 issues missed by 3 rounds of integrity checking — the audit was only possible because the history was intact.
</details>

## 2. Why hash the entry contents instead of just using a timestamp + UUID?

<details>
<summary>Answer</summary>

Content-addressable identity. A hash means "the boundary represents *this specific state*"; a UUID just means "this is a unique entry." The difference matters when you ask "is this resume picking up from the state I think it is?" A hash check answers yes/no. A UUID can't. Content addressing also catches accidental mutation — if someone hand-edits the passport, the hash no longer matches the content. UUIDs would silently survive that mutation.
</details>

## 3. The hash uses JSON Canonical Form. Why not just `json.dumps(...)`?

<details>
<summary>Answer</summary>

`json.dumps` is non-deterministic by default — keys can be in any order, separators can include whitespace. Two semantically identical dicts could hash differently. Canonical Form fixes the key order (alphabetical), strips whitespace, and uses a consistent encoding. `json.dumps(d, sort_keys=True, separators=(",", ":"))` is the minimal canonical form. The RFC (8785) specifies a stricter version with rules about number formatting and Unicode — for production, use a library; for `mini-ars`, sort_keys + minimal separators is enough.
</details>

## 4. Why does the lock have to be held across read + check + append?

<details>
<summary>Answer</summary>

Race conditions. Without the lock, two processes could both read "no prior resume entry exists," then both append, and now you've double-resumed without the check catching it. The atomic unit is "load → verify invariant → mutate" — that whole sequence has to be under the lock. Real ARS's `fcntl.flock(LOCK_EX)` with a 60s timeout is the same shape. If the lock can't be acquired, you fail loudly rather than risk a silent fork.
</details>

## 5. What happens if a fresh session resumes a passport whose schema version it doesn't recognize?

<details>
<summary>Answer</summary>

ARS handles this with explicit migration scripts (`scripts/migrate_literature_corpus_to_v3_9_0.py`, etc.). The pattern: the schema field carries the version (`schema_version: "9"`), and a tool that can't read a version refuses to load — it prints a migration instruction. This is the only safe path; silently loading a new-version passport with old-version logic would corrupt the ledger. For `mini-ars` we ship `"9-mini"` and refuse anything else; in production you'd accept N and N-1 with explicit migration paths between.
</details>
