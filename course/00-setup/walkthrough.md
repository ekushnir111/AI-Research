# Walkthrough — Setting up

A tour of the four files you need to be able to read fluently from day one. Lines refer to the real ARS repo at v3.9.4.2.

## File 1: `requirements-dev.txt`

```text
pyyaml
ruamel.yaml>=0.17
jsonschema[format]>=4.17
```

Three lines. Two YAML parsers (one fast for throwaway dumps, one human-friendly for files we re-read) and JSON Schema validation.

ARS deliberately keeps the runtime dep list minimal — most "logic" lives in Markdown prompts, not Python. The Python side exists only to validate, lint, and adapt.

## File 2: `conftest.py`

```python
"""Pytest bootstrap for repository-root test collection."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ROOT_STR = str(ROOT)

if ROOT_STR not in sys.path:
    sys.path.insert(0, ROOT_STR)
```

The `conftest.py:1-12` is intentional: it makes the repo root importable so that test modules can `from scripts.adapters._common import write_passport`. We will replicate this pattern in `mini-ars/conftest.py`.

## File 3: `README.md` (the install section)

`README.md:43-65` documents both install paths:

```text
/plugin marketplace add Imbad0202/academic-research-skills
/plugin install academic-research-skills
```

vs. the legacy clone-and-symlink path (also still supported). You won't run either yet — we just need the repo on disk for reference.

## File 4: `MODE_REGISTRY.md`

This single file (`MODE_REGISTRY.md:1-100`) is the source of truth for all 25 modes. We'll come back to it in Module 03; for now, scroll through it to internalize the shape:

- 7 modes in `deep-research`
- 10 modes in `academic-paper`
- 6 modes in `academic-paper-reviewer`
- 1 orchestrator + 1 resume mode in `academic-pipeline`

Notice the columns: **Mode**, **Spectrum** (Fidelity / Balanced / Originality), **Output**, **Oversight**, **Triggers**. Every mode in `mini-ars` will fit the same table.
