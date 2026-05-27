# Exercise — Write a BibTeX adapter

## Goal

`mini-ars/adapters/bibtex.py` that consumes a `.bib` file and emits `passport.yaml` + `rejection_log.yaml`.

## Steps

### 1. Schema

`mini-ars/contracts/literature_corpus_entry.schema.json` — minimal version of the real one. Required: `citation_key`, `family`, `year`, `title`, `source_pointer`, `obtained_via`, `obtained_at`.

### 2. Common helpers

`mini-ars/adapters/_common.py`:
- `make_citation_key(family: str, year: int, slug: str = "") -> str` — `"patel2024"` style.
- `now_iso() -> str` — ISO 8601 timestamp.
- `write_passport(path, entries)`, `write_rejection_log(path, rejections)`.

### 3. The parser

`mini-ars/adapters/bibtex.py:parse_bibtex(text: str) -> tuple[list[dict], list[dict]]` — returns (entries, rejections).

A minimal BibTeX parser (don't use `bibtexparser` — write 50 lines):

```bibtex
@article{patel2024,
  author = {Patel, R. and Chen, L.},
  title  = {Empirical study of remote mentorship},
  year   = {2024},
  journal = {JET},
  doi = {10.1234/jet.2024.001}
}
```

Parse:
- entry key = `patel2024`
- type = `article`
- fields = `{author, title, year, journal, doi}`

For each entry:
- Required: `author` + `year` + `title`. Missing any → reject with a logged reason.
- `family` = first author's surname (before comma).
- `source_pointer` = `doi:<doi>` if doi present, else `https://...` if url present, else `bibtex:<key>`.

### 4. CLI

```bash
python adapters/bibtex.py \
    --input fixtures/references.bib \
    --passport out/passport.yaml \
    --rejection-log out/rejections.yaml
```

### 5. Fixture

`mini-ars/tests/fixtures/references.bib` — 5 valid entries + 2 broken (one missing year, one missing author).

### 6. Tests

- 5 valid → 5 passport entries; all schema-valid.
- 2 broken → 2 rejection log entries; reasons human-readable.
- Empty `.bib` → empty passport + empty rejection log (no crash).
- Citation keys are stable: same `.bib` → same passport (deterministic).

## Validation

```bash
python solution/adapters/bibtex.py \
    --input solution/tests/fixtures/references.bib \
    --passport /tmp/passport.yaml \
    --rejection-log /tmp/rejections.yaml
cat /tmp/passport.yaml
cat /tmp/rejections.yaml
```

## Stretch

Add a `contamination_signals` field for entries published in 2024 or later (heuristic from Module 09's preprint signal).

## Definition of done

- 5 valid + 2 broken fixture → expected entry counts in both files.
- All passport entries pass schema validation.
- Re-running the adapter produces byte-identical output (modulo `obtained_at`).
