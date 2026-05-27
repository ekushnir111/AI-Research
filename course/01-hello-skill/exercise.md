# Exercise — Write `mini-ars/research-brief/SKILL.md`

## What you're building

A complete, lint-passing `SKILL.md` for a one-mode toy skill called `research-brief`. It triggers on phrases like *"give me a research brief on X"* and describes what it would do. (Actually wiring it to an agent is Module 02 — for now the Execution Flow can be a TODO comment.)

## Connection to the lesson

You're applying exactly what `lesson.md` covered:

| Lesson concept | What you'll write |
|---|---|
| The frontmatter contract (six required fields) | The `---` block at the top of your file |
| `description` is the routing string | A paragraph ending with `Triggers on: <keywords>` |
| The body has a conventional shape | Four required H2 sections in the body |

## Success signal

```bash
python course/01-hello-skill/solution/scripts/check_skill_frontmatter.py \
    mini-ars/research-brief/SKILL.md
```

Exit code 0 → you're done. Exit code 1 → the first violation is printed; fix it and re-run.

The companion pytest:

```bash
pytest course/01-hello-skill/solution/tests/test_skill_frontmatter.py -v
```

runs the same check on the reference solution plus the negative-case tests.

(Run both commands from the repo root — the directory that contains `course/`, `mini-ars/`, and `ars/`.)

---

## Constraints

**Frontmatter** must include:

- `name: research-brief` (must match the folder name).
- `description`: ≥80 characters, ending with `Triggers on: <comma-separated keyword list>`.
- `metadata.version`: a semver string (e.g. `0.1.0`).
- `metadata.last_updated`: today's date as `YYYY-MM-DD`.
- `metadata.status`: `experimental` (you're learning).
- `metadata.data_access_level`: `raw` (a research brief consumes arbitrary input).
- `metadata.task_type`: `open-ended` (the brief is prose, not auto-gradable).

**Body** must have these H2 sections (the lint checks for each):

- `## Quick Start`
- `## Trigger Conditions` (include `### Trigger Keywords` and `### Does NOT Trigger` H3s)
- `## Modes`
- `## Execution Flow`

**Length:** aim for ~80–120 lines. Clarity over completeness — you're not building production-grade yet.

## Suggested mode design

One mode, called `quick`. It produces a fixed 3-section brief:

1. Topic in one sentence.
2. 3 candidate research questions.
3. 5 keywords for follow-up search.

## Steps

1. Open `ars/deep-research/SKILL.md` in one pane and your new `mini-ars/research-brief/SKILL.md` in another.
2. Write the frontmatter first. Copy the *structure*; rewrite the *strings*.
3. Run the lint. Read the first error message. Fix only that one. Re-run.
4. Repeat until the lint passes.
5. Write the body one H2 section at a time. The Execution Flow can be `TODO: agent dispatch — Module 02`.
6. Re-run the lint to confirm the body sections are present.

## Stretch (optional)

Add a Traditional Chinese (or any second-language) keyword line under `### Trigger Keywords`. Confirm the lint still passes. This previews Module 03's "trigger keyword craft" discussion.

## When you're done

- The lint exits 0 on your file.
- The pytest suite passes.
- You can read your own SKILL.md and say *why* each field is there and *what fails* if you remove it.

## Reference solution

A complete reference lives at `course/01-hello-skill/solution/research-brief/SKILL.md`. Don't peek until you've made an honest attempt — the friction of failing the lint a few times is where the learning happens. The reference also includes some sections beyond the required four (`## Output Schema`, `## Anti-Patterns`, `## References`) as examples of what a more fleshed-out skill looks like; those are not required for Module 01.
