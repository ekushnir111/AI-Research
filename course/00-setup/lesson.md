# Module 00 — Setup

> Time: ~30 minutes. Goal: a working dev environment, the real ARS repo cloned, its test suite passing, and a `mini-ars/` scaffold for the rest of the course.

## Why this module exists

Before you can rebuild ARS from scratch, you need the original under your fingertips. You will reference real file paths and line numbers in every later module; the schemas you write in Modules 4–9 are designed to validate alongside the real ones.

The course also builds a parallel project — `mini-ars/` — which mirrors ARS's structure at roughly 10% scale. The choice to build *alongside* rather than read-only is deliberate: rebuilding the architecture is what makes the architecture stick. By the end you'll have two repos: the real ARS for reference, and your own `mini-ars` as proof of comprehension.

## Mental model

You will spend most of your time with three categories of file:

```mermaid
flowchart LR
    SKILL["<b>SKILL.md</b><br/>(prose contract<br/>Claude reads at runtime)"]
    Agent["<b>agents/*_agent.md</b><br/>(prose contract<br/>Claude reads at dispatch)"]
    Schema["<b>contracts/*.schema.json</b><br/>(machine contract<br/>CI validates artifacts)"]
    Lint["<b>scripts/check_*.py</b><br/>(machine enforcement<br/>CI validates prose)"]

    SKILL --> Agent
    Agent --> Schema
    Schema -. lint .-> SKILL
    Lint -. lints .-> SKILL
    Lint -. lints .-> Agent
    Lint -. validates .-> Schema

    classDef prose fill:#e6f4ff,stroke:#1677ff
    classDef machine fill:#f6ffed,stroke:#52c41a
    class SKILL,Agent prose
    class Schema,Lint machine
```

Prose contracts (the `.md` files) describe behavior; machine contracts (the JSON schemas) describe data shapes; lints (the Python scripts) check that the prose matches the machine. There is no compiler — there is a cycle: write prose → write schema → write lint → loop until the lint passes for every file.

## Prerequisites

- **Python 3.10+** (`python3 --version`).
- **Git**.
- **Claude Code CLI** — `curl -fsSL https://claude.ai/install.sh | bash` (per `QUICKSTART.md` in the real repo). You can complete every exercise in this course *without* Claude Code installed — the tests don't call an LLM — but it's the natural runtime for the artifact you're building.
- **An editor that renders Markdown side-by-side.** VS Code or Cursor work well.

## What you will install

- `pyyaml`, `ruamel.yaml`, `jsonschema[format]` — matches `requirements-dev.txt:1-3` in the real repo. We will use these in every later module.
- `pytest` — for running the test suite.

## Common pitfalls

- **"My pytest collection fails"** — Make sure you run pytest from the repo root. The `conftest.py:5-12` at the root inserts the repo into `sys.path`; running pytest from a subdirectory bypasses that.
- **"`jsonschema` import is missing `format-checker`"** — the requirement uses `jsonschema[format]`, not bare `jsonschema`. The `[format]` extra pulls in `rfc3339-validator` etc., which several ARS schemas rely on.
- **"My YAML output looks weird"** — `ruamel.yaml` preserves comments and key ordering; `pyyaml` does not. ARS uses `ruamel.yaml` for any file a human might edit (passports). Use `pyyaml` only for throwaway dumps.

Move on to `walkthrough.md` for the file-by-file tour.
