# Walkthrough — `scripts/adapters/folder_scan.py`

The reference adapter. ~200 lines.

## Top-of-file imports + path setup

```python
from __future__ import annotations
import argparse, re, sys
from pathlib import Path

_THIS = Path(__file__).resolve()
_REPO_ROOT = _THIS.parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from scripts.adapters._common import (
    make_citation_key, path_to_file_uri,
    write_passport, write_rejection_log, now_iso,
)
```

Note the `_common` import. ARS factors shared helpers into one module so every adapter has the same `make_citation_key`, `path_to_file_uri`, `write_passport`, `write_rejection_log`, and `now_iso`. That keeps the schema-conformance logic in one place.

## ADAPTER_NAME + version

```python
ADAPTER_NAME = "folder_scan.py"
ADAPTER_VERSION = "1.0.0"
```

These end up in the `obtained_via` field on every entry. Auditable origin: a passport entry can be traced back to the adapter and version that produced it.

## Filename regexes

```python
RE_FAMILY_UNDERSCORE = re.compile(r"^([A-Z][A-Za-z]*)_((?:19|20)\d{2})(?:_(.*?))?\.[A-Za-z0-9]+$")
RE_FAMILY_YEAR = re.compile(r"^([A-Z][A-Za-z]*)((?:19|20)\d{2})[_\-.\s]?(.*?)\.[A-Za-z0-9]+$")
```

Two regexes for two filename conventions. Files matching neither go to the rejection log.

The comment in the source notes:

> Files whose filename cannot be parsed for both family and year are rejected. Non-Latin filenames (e.g. CJK characters) are rejected; Unicode filename support is a future extension opportunity.

This is honest documentation. The adapter has known limits; instead of pretending to be universal, it logs the rejections and tells the user what's not covered.

## The scan loop

The body (you can read it directly):

```python
for pdf in input_dir.iterdir():
    if not pdf.is_file():
        continue
    m1 = RE_FAMILY_UNDERSCORE.match(pdf.name) or RE_FAMILY_YEAR.match(pdf.name)
    if not m1:
        rejections.append({
            "filename": pdf.name,
            "reason": "filename does not match {Family}_{Year} or {Family}{Year} convention",
        })
        continue
    family, year, slug = m1.group(1), int(m1.group(2)), m1.group(3) or ""
    entries.append({
        "citation_key": make_citation_key(family, year, slug),
        "family": family,
        "year": year,
        "title": (slug or pdf.stem).replace("_", " ").title(),
        "source_pointer": path_to_file_uri(pdf),
        "obtained_via": ADAPTER_NAME,
        "obtained_at": now_iso(),
    })
```

The contract per entry: `citation_key`, `family`, `year`, `title`, `source_pointer`, `obtained_via`, `obtained_at`. Nothing else. The adapter doesn't try to fill `doi` or `abstract` — those would require reading the PDF, which the adapter explicitly doesn't do.

## Output

```python
write_passport(args.passport, entries)
write_rejection_log(args.rejection_log, rejections)
```

Both files always emitted, even when empty. The CI lint `scripts/check_literature_corpus_schema.py` validates both.

## What `mini-ars` does similarly

We write a `bibtex.py` adapter following the same shape:

1. `ADAPTER_NAME = "bibtex.py"`, `ADAPTER_VERSION = "0.1.0"`.
2. Parse `.bib` file (using a tiny parser, not a full library).
3. For each entry: extract `author`, `year`, `title`, `doi`, `url`.
4. Validate required fields; emit passport entry or rejection log entry.
5. Always emit both YAML files.

The structure is identical. The parsing logic differs (PDF filenames vs BibTeX records), but the schema-conformance, rejection-log discipline, and provenance fields are the same. This is the architectural payoff of the input port: new adapters take ~100 lines, not ~1000.

## What we skip

The real `_common.py` includes:
- Robust handling of `path_to_file_uri` for non-POSIX paths.
- Conflict resolution when two adapters produce the same `citation_key`.
- Optional contamination signal computation.

For `mini-ars` we use a minimal helper and skip the corner cases. The contract is what matters.
