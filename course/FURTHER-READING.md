# Further Reading

Papers, repos, and docs that inform the architecture you just rebuilt.

## Primary papers

### Lu et al. (2026) — *The AI Scientist*
*Nature* 651:914–919. The first fully autonomous AI research system to publish a paper through blind peer review (ICLR 2025 workshop). The **Limitations** section enumerates the failure modes ARS's 7-mode checklist (`academic-pipeline/references/ai_research_failure_modes.md`) is built around: implementation bugs, hallucinated results, shortcut reliance, bug-as-insight reframing, methodology fabrication, frame-lock, citation hallucinations.

Also: **Figure 1c** distinguishes template-based vs template-free workflows — the source of ARS's Fidelity ↔ Originality spectrum (`shared/mode_spectrum.md`, Module 03 of this course).

### Zhao et al. (2026-05) — "Citation hallucination at corpus scale"
arXiv:2605.07723. Audited 111M references across arXiv, bioRxiv, SSRN, and PMC. Conservative estimate: **146,932 hallucinated citations in 2025 alone**, with mid-2024 inflection. The paper's L3 ("claim faithfulness") characterization is the direct motivation for ARS v3.7.3 + v3.8.

### Walters & Wilder (2023)
*Scientific Reports* 13, 14045. The foundational measurement: GPT-3.5 fabricated 55% of citations; GPT-4 fabricated 18%. Even real citations had 24–43% bibliographic errors. Cited in `integrity_verification_agent.md:80`.

### Adams et al. (2026)
arXiv:2602.05930. The 5-type citation hallucination taxonomy (TF / PAC / IH / PH / SH) used in `integrity_verification_agent.md:35-65`. Includes the compound deception patterns (author spoofing, mashup, temporal masking, DOI misdirection).

### Song, Song, Pfister & Yoon (2026) — PaperOrchestra
arXiv:2604.05018. Google. Inspired ARS v3.3's Semantic Scholar API verification, anti-leakage protocol, VLM figure verification, and score trajectory tracking.

### Wang & Zhang (2026) — Collaboration depth
IJETHE 23:11. The 4-dimension framework (Delegation Intensity / Cognitive Vigilance / Cognitive Reallocation / Zone Classification) behind ARS v3.5's `collaboration_depth_agent`.

## ARS-adjacent repos

- **[Imbad0202/academic-research-skills](https://github.com/Imbad0202/academic-research-skills)** — the source. Read `docs/ARCHITECTURE.md` and `MODE_REGISTRY.md` end-to-end.
- **[Imbad0202/academic-research-skills-codex](https://github.com/Imbad0202/academic-research-skills-codex)** — sibling distribution for Codex CLI. Same workflow content, single `$academic-research-suite` skill with `ars-*` aliases.
- **[Imbad0202/experiment-agent](https://github.com/Imbad0202/experiment-agent)** — fills the gap between ARS Stage 1 (RESEARCH) and Stage 2 (WRITE) for projects that involve running experiments. Pause ARS after Stage 1; run experiments; bring results back via Material Passport.
- **[aspi6246/Claude-Code-Skills-for-Academics](https://github.com/aspi6246/Claude-Code-Skills-for-Academics)** — credited in the ARS README as the source of v3.1's read-only constraint pattern and "teach how to think, not just procedures" approach.

## Anthropic / Claude Code docs

- **[Claude Code setup](https://docs.claude.com/en/docs/claude-code/setup)** — install, API keys, IDE integrations.
- **[Plugin authoring](https://docs.claude.com/en/docs/claude-code/plugins)** — official docs for `.claude-plugin/`, commands, hooks.
- **[Skill authoring](https://docs.claude.com/en/docs/claude-code/skills)** — the spec for SKILL.md frontmatter and discovery.

## JSON Schema

- **[JSON Schema Draft 2020-12](https://json-schema.org/draft/2020-12/schema)** — the spec ARS uses for every machine-readable contract.
- **[RFC 8785: JSON Canonical Form](https://www.rfc-editor.org/rfc/rfc8785)** — the canonicalization used for the Material Passport hash.

## Process and methodology

- **[PRISMA 2020 Statement](https://www.prisma-statement.org/)** — the systematic-review protocol ARS's `systematic-review` mode follows.
- **[APA 7.0 Manual](https://apastyle.apa.org/)** — citation format default for `deep-research` output.
- **[FINER framework](https://en.wikipedia.org/wiki/FINER_research_framework)** — the research-question rubric in `research_question_agent.md` (and the FNR simplification in the course's Module 02).
- **[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)** — the source-available license ARS ships under. Not OSI-approved (restricts commercial use); deliberate.

## On honesty primitives

- **OpenAI's "How AI talks about itself" guidance** — the LLM-as-judge calibration literature broadly. Useful background on FNR / FPR tradeoffs in evaluator design.
- **GPTZero's NeurIPS 2025 report** ([gptzero.me/news/neurips/](https://gptzero.me/news/neurips/)) — 100+ hallucinated citations in 53 papers that passed 3+ peer reviewers. Cited in `integrity_verification_agent.md`.

## If you want to go deeper

- Read every file in `shared/contracts/passport/` and reverse-engineer the `claim_audit_result` cross-field invariants (`scripts/check_claim_audit_consistency.py`). It's the densest schema-and-lint pair in the repo.
- Walk through the v3.6.7 "Downstream Agent Pattern Protection" spec (`docs/design/2026-04-29-ars-v3.6.7-downstream-agent-pattern-protection-spec.md`). It's a 200-line design doc that names a class of bug (Pattern C3) and codifies its lint.
- Compare `pipeline_orchestrator_agent.md` in v3.7.0 vs v3.9.2 to see how scope-inflation hot-fixes layered on (the v3.9.2 Phase Boundary block didn't exist in v3.7.0).
