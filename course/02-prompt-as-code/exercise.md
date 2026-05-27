# Exercise — `topic_scoper_agent.md`

## Goal

Write a complete agent file at `mini-ars/research-brief/agents/topic_scoper_agent.md` that:

- Has all nine canonical sections.
- Uses a simplified 3-dimension FNR framework (Feasible / Novel / Relevant) — chosen so it's tractable at toy scale.
- Declares a Markdown-shaped output schema matching the structure your SKILL.md (Module 01) promised.
- Carries an explicit Phase Boundary statement.
- Includes an Anti-Patterns block with at least 2 `IRON RULE` markers.

## Inputs and outputs

**Input:** the user's topic phrase (e.g., "AI in code review") + the SKILL.md description that triggered the skill.

**Output:** a fixed Markdown block:

```markdown
### Topic
<one-sentence research statement>

### Candidate Research Questions
1. **Q1** — <question text> (F: <1-5>, N: <1-5>, R: <1-5>, avg: <avg>)
2. **Q2** — <question text> (F: <1-5>, N: <1-5>, R: <1-5>, avg: <avg>)
3. **Q3** — <question text> (F: <1-5>, N: <1-5>, R: <1-5>, avg: <avg>)

### Search Keywords
- <kw1>
- <kw2>
- <kw3>
- <kw4>
- <kw5>
```

## Steps

1. Copy `deep-research/agents/research_question_agent.md` next to your new file as a reference.
2. Write the frontmatter (`name`, `description` — keep description ≤ 1 sentence).
3. Write the Role Definition. One paragraph. Resist credentials theater.
4. Write the Phase Boundary. Reuse the v3.9.2 wording template. Your phase is `Phase 1 (Scoping)`; your sole deliverable is the 3-section research brief.
5. Write 3 Core Principles (mirrors of ARS's first three, simplified).
6. Write the FNR Framework table (3 rows × 2 columns).
7. Write the Process — 4 steps maximum, each with 2–4 bullets.
8. Write the Output Schema — copy the Markdown block from above.
9. Write Anti-Patterns — 2+ `IRON RULE` items. Suggested first iron rule: "Never invent papers in keywords."
10. Write References — at minimum link back to `deep-research/agents/research_question_agent.md` and to this course module.

## Validation

A schema-aware linter ships in `solution/scripts/check_agent_file.py`. It validates:

- frontmatter has `name` + `description`
- all required H2 sections are present
- a Phase Boundary block has both `MUST NOT` and `MAY READ` clauses
- Anti-Patterns has at least one `IRON RULE` token

Run:

```bash
python solution/scripts/check_agent_file.py \
    mini-ars/research-brief/agents/topic_scoper_agent.md
```

The pytest at `solution/tests/test_agent_file.py` runs the same checks against the reference solution and several deliberately broken fixtures.

## Stretch

Add a "Differences from `deep-research/research_question_agent`" disambiguation table. Capture: scope (toy vs production), framework (3-dim vs 5-dim), oversight (Low vs Very High), iteration mode (single-shot vs iterative).

## Definition of done

- `python solution/scripts/check_agent_file.py <your-file>` exits 0.
- `pytest solution/tests/test_agent_file.py` passes.
- The file is readable: a peer can scan it in under 3 minutes and understand the agent's responsibilities and limits.
