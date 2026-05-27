# Quick checks — Module 00

## 1. Why does ARS ship a `conftest.py` at the repo root rather than relying on package install?

<details>
<summary>Answer</summary>

ARS is not packaged as an installable Python distribution. Most of the value is in Markdown files. The Python scripts are validation and adapter tooling — keeping them runnable directly out of the checkout (via the `sys.path` insertion in `conftest.py:5-12`) avoids the overhead of `setup.py` / `pyproject.toml` and keeps the "edit a file, run pytest" loop fast.
</details>

## 2. Which YAML library does ARS reach for when writing a Material Passport, and why?

<details>
<summary>Answer</summary>

`ruamel.yaml>=0.17` (requirements-dev.txt:2). It preserves comments and key ordering through a round-trip, which matters because passports are human-readable and often hand-edited. `pyyaml` would strip comments and re-sort keys on every save. The two libraries coexist in the dep list because cheap throwaway dumps (where ordering doesn't matter) can use the faster `pyyaml`.
</details>

## 3. What does `jsonschema[format]` give you that bare `jsonschema` does not?

<details>
<summary>Answer</summary>

The `[format]` extra installs `rfc3339-validator`, `email-validator`, and similar validators so that JSON Schema `"format": "date-time"`, `"format": "email"`, etc., actually validate values rather than silently passing them. Several ARS schemas — for example `reset_ledger_entry.schema.json`'s `generated_at` field — depend on RFC 3339 timestamps being verified.
</details>

## 4. The course will build `mini-ars/` alongside the real ARS. Why not just modify ARS directly?

<details>
<summary>Answer</summary>

Three reasons. (1) ARS is large and the production lints assume a state of completion; learning is faster against a tiny scaffold. (2) The license (CC BY-NC 4.0) permits adaptation, but keeping your version separate avoids accidental coupling. (3) Pedagogically, rebuilding forces you to encounter every design decision yourself; modifying lets you skim past the parts you don't yet understand.
</details>

## 5. The real ARS has 1561 tests but none of them call an LLM. What does that tell you about what is being tested?

<details>
<summary>Answer</summary>

ARS tests **schemas, lints, and code paths** — not generation quality. The LLM is treated as a black box at test time. Generation quality is gated separately, in the calibration runner (`scripts/test_claim_audit_calibration.py`) which evaluates against a 20-tuple gold set with FNR<0.15 / FPR<0.10 thresholds. This separation matters: code-side tests can run in 30 seconds in CI; gold-set calibration is expensive and runs on demand. Keep the same separation in `mini-ars`.
</details>
