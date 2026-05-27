# Academic Research Skills — Build-It-From-Scratch Course

> A 4-week, 14-module course that teaches the architecture of [`Imbad0202/academic-research-skills`](https://github.com/Imbad0202/academic-research-skills) (ARS) by **rebuilding a miniature version of it from the ground up**. You will leave with a working Claude Code plugin (`mini-ars`) shaped exactly like ARS at ~10% scale, plus the conceptual toolkit to extend ARS itself.

## What you'll learn

By the end of the course you will be able to:

1. **Author** a Claude Code skill from scratch — `SKILL.md` frontmatter, trigger keywords, modes, agent dispatch.
2. **Design** a multi-agent pipeline with strict Phase Boundaries and a typed handoff contract.
3. **Implement** the honesty primitives ARS uses: concession threshold, three-layer citation emission, claim-ref alignment audit, anti-leakage.
4. **Build** a Material Passport — a versioned, resumable state object that crosses session boundaries.
5. **Package** a plugin: marketplace + slash commands + SessionStart hooks.
6. **Apply** the same architecture to a *different* domain (capstone).

## Who this is for

Intermediate AI builders. Assumed:
- Python 3.10+, shell, Markdown.
- One prior LLM API integration.
- Familiar with JSON Schema, YAML, pytest.

Not assumed: Claude Code experience, agent frameworks, academic publishing.

## Time budget

~30–40 hours total over 4 weeks. ~2–3 hours per module + ~6 hours for the capstone.

## Prerequisites

```bash
python3 --version    # 3.10+
git --version
```

For the live skill demo: install Claude Code CLI per the [Setup docs](https://docs.claude.com/en/docs/claude-code/setup). You can complete every exercise *without* it — the tests don't call an LLM — but it's the natural runtime for the artifact you're building.

## Setup

```bash
# Clone the real ARS for reference
git clone https://github.com/Imbad0202/academic-research-skills.git ~/code/ars

# Clone the course
git clone <this-course-url> ~/code/ars-course
cd ~/code/ars-course

# Install
python3 -m venv .venv
source .venv/bin/activate
pip install pyyaml 'ruamel.yaml>=0.17' 'jsonschema[format]>=4.17' pytest
```

Module 00 walks through this in detail.

## Course layout

```
course/
├── README.md                  ← this file
├── SYLLABUS.md                ← module sequence + rationale
├── 00-repo-map.md             ← reference: what's in the real ARS
├── 00-setup/                  ← dev environment
├── 01-hello-skill/            ← SKILL.md from scratch
├── 02-prompt-as-code/         ← your first agent
├── 03-modes-and-spectrum/     ← Fidelity ↔ Originality
├── 04-handoff-contracts/      ← schemas before agents
├── 05-multi-agent-pipeline/   ← three agents in a row
├── 06-quality-gates/          ← machine + human ack
├── 07-failure-mode-checklist/ ← the 7-mode audit
├── 08-devils-advocate/        ← concession threshold
├── 09-citation-audit/         ← 3-layer + L3 audit
├── 10-material-passport/      ← state across sessions
├── 11-adapters/               ← literature_corpus input port
├── 12-plugin-packaging/       ← marketplace + commands + hooks
├── 13-orchestrator/           ← the state machine
├── final-project/             ← capstone (port to a new domain)
├── GLOSSARY.md                ← every term, in order of appearance
└── FURTHER-READING.md         ← primary papers + adjacent repos
```

## Each module has the same shape

- **`lesson.md`** — the *why*. Concept, motivation, mental model, common pitfalls.
- **`walkthrough.md`** — the *what*. Annotated tour of real ARS files with `path/to/file.ext:LINE` references.
- **`exercise.md`** — the *how*. A runnable task that forces you to apply the concept.
- **`solution/`** — working reference implementation. Run the tests; read the code.
- **`checks.md`** — 3–5 quick-check questions with answers behind `<details>` tags.

## How to use the course

1. Read `00-repo-map.md` first — it's the reference baseline every later module cites.
2. Read `SYLLABUS.md` to see the progression.
3. Work modules in order. Every later module assumes the `mini-ars` scaffold from earlier modules.
4. Run the solution tests at the end of each module:
   ```bash
   cd course/<module>/
   python3 -m pytest solution/tests/ -v --basetemp=/tmp/pyt
   ```
5. Don't skip Week 3 (failure modes, devil's advocate, citation audit). It's the architectural heart of ARS.

## Verification

Each module ships with passing pytest tests:

| Module | Tests | Topic |
|---|---|---|
| 00 | 5 | environment smoke |
| 01 | 6 | SKILL.md frontmatter lint |
| 02 | 7 | agent file template lint |
| 03 | 5 | modes consistency lint |
| 04 | 5 | research brief schema + 3 invariants |
| 05 | 6 | 3-agent pipeline end-to-end |
| 06 | 11 | integrity gate (M2/M4/M7 + override/ack) |
| 07 | 21 | full 7-mode checklist + verifier protocol |
| 08 | 11 | DA score-then-respond + concession tracker |
| 09 | 10 | 3-layer parse + L3 audit aggregator |
| 10 | 11 | Material Passport CLI + double-resume |
| 11 | 8 | BibTeX adapter + rejection log |
| 12 | 8 | plugin manifest lint |
| 13 | 11 | 3-stage orchestrator + retry + resume |

Total: **125 tests**. Run from each module's directory with `pytest --basetemp=/tmp/pyt` (the workspace mount needs an external basetemp for tmp_path cleanup).

## What's deliberately NOT in the course

- A live LLM integration. All agents are fixture-driven Python stubs so tests are deterministic and free. Real LLM dispatch is one swap-out away.
- The full v3.9 cross-index triangulation gate (S2 + OpenAlex + Crossref). Covered conceptually in Module 09; implementation is optional reading.
- Sprint Contracts / generator-evaluator dual-track (v3.6.6). Referenced in Module 08, mechanism left as further reading.
- LaTeX/Pandoc output mechanics. Mechanical conversion, not architecture.
- Chinese citation rules (APA 7.0 zh-TW). Referenced but not exercised.

## License

Same as the source: CC BY-NC 4.0. The course is freely usable for noncommercial educational purposes (research groups, labs, courses, self-study). Commercial use of the course material requires separate licensing.

If you publish artifacts based on this course (a derived skill, a port to a different domain), please cite:

```
Based on Academic Research Skills by Cheng-I Wu (https://github.com/Imbad0202/academic-research-skills),
adapted via "ARS Build-It-From-Scratch Course."
```

## Acknowledgments

The architecture all the way down belongs to **Cheng-I Wu** and the ARS contributors. This course only reframes the existing ARS work as a sequenced curriculum. Every architectural insight in the lessons traces back to a real decision documented in the ARS commit history, design specs, or agent prompts.

## Next steps

- Module 00 to start.
- `GLOSSARY.md` for any term you don't recognize.
- `FURTHER-READING.md` for the primary papers — especially Lu et al. (2026), Zhao et al. (2026), and Walters & Wilder (2023).
- `final-project/README.md` once Module 13 is done.
