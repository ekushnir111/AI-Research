# Exercise — Add `socratic` and `lit-review` modes

## Goal

Extend `mini-ars/research-brief` from one mode (`quick`) to three modes (`quick`, `socratic`, `lit-review`) and create `mini-ars/MODE_REGISTRY.md` as the cross-skill single source of truth.

## Constraints

- `socratic` must be Originality / Very High oversight and use intent-based activation (not just keywords).
- `lit-review` must be Fidelity / Medium oversight with a fixed-template output.
- The Modes table in `SKILL.md` must match `MODE_REGISTRY.md` row-for-row.
- Each new mode entry includes a "Triggers" column with at least 2 example phrases.

## Steps

1. Create `mini-ars/MODE_REGISTRY.md`. Top section: `## research-brief (3 modes)`. Add three rows.
2. Update `mini-ars/research-brief/SKILL.md`:
   - Expand the Modes table to 3 rows.
   - Add a `### Socratic Mode Activation` block similar to `deep-research/SKILL.md:130-160`, listing 4 intent signals.
   - Add a `### Lit-Review Mode Activation` block — keyword-only routing is fine here.
   - Add a `### Default Rule` note: when intent is ambiguous between `socratic` and `quick`, prefer `socratic`.
3. (Optional but recommended) Create `mini-ars/shared/mode_spectrum.md` and add the 3 rows.

## Output schemas per mode

- `quick` — already defined in Module 02. The 3-section fixed brief.
- `socratic` — *no fixed schema*. Each turn is free dialogue. The mode ends with an `[INSIGHT: ...]` collection captured into the output.
- `lit-review` — fixed Markdown:
  ```markdown
  ### Topic
  <statement>

  ### Sources (≥ 5)
  - [S01] <citation> — relevance: core | supporting | peripheral; tier: 1-4
  - ...

  ### Synthesis
  <2-3 paragraphs identifying themes, contradictions, and gaps>
  ```

## Validation

`solution/scripts/check_modes_consistency.py` validates that:

- `mini-ars/MODE_REGISTRY.md` exists and lists the same modes as `SKILL.md`.
- Every mode row in both files has Mode / Spectrum / Output / Oversight / Triggers columns.
- Spectrum values are in the closed set `{Fidelity, Balanced, Originality}`.
- Oversight values are in the closed set `{Low, Medium, High, Very High}`.
- `socratic` has an Activation block in SKILL.md.

Run:
```bash
python solution/scripts/check_modes_consistency.py mini-ars/research-brief/
```

Tests in `solution/tests/test_modes_consistency.py`.

## Stretch

Add a `## Distinction from <peer>` table in SKILL.md disambiguating `socratic` vs `quick` and `lit-review` vs `quick`. Three rows: scope, output, when to use.

## Definition of done

- All 3 modes appear consistently in both `MODE_REGISTRY.md` and `SKILL.md`.
- `python solution/scripts/check_modes_consistency.py mini-ars/research-brief/` exits 0.
- `pytest solution/tests/test_modes_consistency.py` passes.
- You can articulate why `socratic` is Originality and `lit-review` is Fidelity, citing Lu et al. (2026).
