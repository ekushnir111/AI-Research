# Module 11 — Adapters (the input port)

> Time: ~2 hours. Goal: build a BibTeX adapter that consumes a `.bib` file and emits passport-conformant `literature_corpus[]` entries.

## Why adapters?

A research workflow doesn't start with a blank slate. Users have:

- A Zotero library.
- A folder of PDFs named `Family_Year_title.pdf`.
- An Obsidian vault with `[[link]]`-style cross-references.
- A `.bib` file from a previous project.
- A spreadsheet from a librarian.

ARS solves this with an **input port** — a schema (`literature_corpus_entry.schema.json`) that anyone's data can be transformed into. The transformer is an **adapter**. The contract is the schema; everything else is the adapter's problem.

```mermaid
flowchart LR
    Z[Zotero] --> AZ[zotero.py adapter]
    F[Folder of PDFs] --> AF[folder_scan.py adapter]
    O[Obsidian vault] --> AO[obsidian.py adapter]
    B[.bib file] --> AB[bibtex adapter]
    C[Custom CSV] --> AC[your_adapter.py]

    AZ --> P
    AF --> P
    AO --> P
    AB --> P
    AC --> P

    P["passport.yaml<br/>(literature_corpus[])"]
    R["rejection_log.yaml<br/>(always emitted)"]

    P --> ARS[Phase 1 agents<br/>consume corpus]
    AZ --> R
    AF --> R
    AO --> R
    AB --> R
    AC --> R

    classDef adapter fill:#fffbe6,stroke:#d48806
    classDef target fill:#f0f5ff,stroke:#2f54eb,stroke-width:2px
    class AZ,AF,AO,AB,AC adapter
    class P target
```

The adapter runs **out-of-band** — before any ARS session starts. The schema is the only contract between adapter and consumer.

## The schema as boundary

`shared/contracts/passport/literature_corpus_entry.schema.json` is the boundary. Once an entry passes that schema, the consumer (`bibliography_agent`, `literature_strategist_agent`) doesn't care whether it came from Zotero or a CSV.

Required fields:

- `citation_key` — your stable identifier (e.g., `patel2024`).
- `family` — first author's family name (used for deduplication).
- `year` — integer.
- `title` — string.
- `source_pointer` — a URI: `file://...`, `https://...`, `doi:10.xxx/...`.
- `obtained_via` — adapter name (`folder_scan`, `zotero`, `obsidian`, `bibtex`, `manual`).
- `obtained_at` — ISO date when the entry was captured.

Optional:
- `contamination_signals` — sub-object (Module 09's territory).
- `authors`, `venue`, `doi`, `abstract`, `tags`.

## The rejection log

Every adapter emits *two* files:

1. `passport.yaml` — the accepted entries.
2. `rejection_log.yaml` — the rejected entries, with a reason for each.

The rejection log is mandatory — even if empty. It exists so the user can audit *what the adapter didn't include*. The adapter's silent skip is what the lint catches: every dropped entry must have a logged reason.

This pattern is taken from `academic-pipeline/references/literature_corpus_consumers.md` Iron Rule 2: "No silent skip."

## The 4 Iron Rules (Phase 1 consumers)

When a Phase 1 agent receives a corpus, it must:

1. **Same criteria.** Apply the same inclusion/exclusion criteria to corpus entries as to externally-searched entries.
2. **No silent skip.** Skipped corpus entries get logged with a reason.
3. **No corpus mutation.** Consumers never modify, backfill, or derive new content into `literature_corpus[]`. Read only.
4. **Graceful parse failure.** If the corpus can't be parsed, emit `[CORPUS PARSE FAILURE: <cause>]` and fall back to external-DB-only flow.

These four are enforced by `scripts/check_corpus_consumer_protocol.py` in real ARS.

## Filename heuristics

`scripts/adapters/folder_scan.py:38-44` uses three regex conventions:

```python
RE_FAMILY_UNDERSCORE = re.compile(r"^([A-Z][A-Za-z]*)_((?:19|20)\d{2})(?:_(.*?))?\.[A-Za-z0-9]+$")
RE_FAMILY_YEAR = re.compile(r"^([A-Z][A-Za-z]*)((?:19|20)\d{2})[_\-.\s]?(.*?)\.[A-Za-z0-9]+$")
```

`Patel_2024_remote_mentorship.pdf` → matches the first regex; family=`Patel`, year=`2024`, slug=`remote_mentorship`.

`Patel2024_remote_mentorship.pdf` → matches the second.

Files that match neither are rejected with a logged reason. The adapter never tries to parse PDF content — that's outside its scope.

For BibTeX, the parsing is structured (every entry has explicit keys), so heuristics aren't needed.

## Common pitfalls

- **Adapter touches the source.** If your adapter renames PDFs or moves them, you've violated "no corpus mutation" by extension. Adapters read only.
- **Adapter without a rejection log.** Silent skips compound across runs.
- **Citation key not stable.** If `citation_key` changes between runs, every cross-reference breaks. Stable means: same input → same key, even when re-run.
- **Schema not validated before write.** Catch invariant violations at the adapter, not at the consumer.

## What you'll build

- A BibTeX adapter that:
  - Reads a `.bib` file.
  - Parses each entry.
  - Emits `passport.yaml` with `literature_corpus[]`.
  - Emits `rejection_log.yaml` with anything dropped (entries missing year, missing family, malformed).
- A test corpus: 5 valid entries + 2 broken entries.
- Tests that confirm the 5 valid produce 5 passport entries, the 2 broken produce 2 rejection log entries with explanatory reasons.
