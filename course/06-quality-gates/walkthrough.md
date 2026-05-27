# Walkthrough — Stage 2.5 in `academic-pipeline`

A tour of the real ARS integrity gate.

## `academic-pipeline/SKILL.md` declares the gate

`academic-pipeline/SKILL.md:60-80` lists Stage 2.5 in the table:

```markdown
| **2.5** | **INTEGRITY** | **integrity_verification_agent** | **pre-review** | **Integrity verification report + corrected paper** |
```

Three things to notice:

- The agent name is **bold** in the source. ARS uses bolding to flag mandatory stages.
- The mode is `pre-review` — distinct from Stage 4.5's `final-check` mode. Pre-review samples 30% of claims; final-check samples 100% (per `academic-pipeline/references/claim_verification_protocol.md`).
- The deliverable is both "report" *and* "corrected paper" — if the gate fails, the paper goes back to the producer for repair.

## `integrity_verification_agent.md` — anti-hallucination mandate

Open `academic-pipeline/agents/integrity_verification_agent.md:1-30`:

> ## Role Definition
>
> You are an academic integrity verification specialist. Your responsibility is to perform 100% verification of all references, citation sources, and data **before** a paper/report is submitted for peer review and **after** revisions are completed. You do not make subjective quality judgments (that is the reviewer's job) — you only perform factual verification.
>
> **Core principle: Zero tolerance.** Every single fabricated reference or erroneous citation must be found.

Three load-bearing phrases:

- "100% verification" — not sampling, not heuristic.
- "do not make subjective quality judgments" — the gate is binary, not aesthetic.
- "Zero tolerance" — the gate doesn't grade; it filters.

Then the **Anti-Hallucination Mandate** at line 13:

> The greatest threat to reference integrity is **same-source hallucination**: when the AI that wrote the paper and the AI verifying it share the same training data, fabricated references that "feel right" will pass undetected.

The fix:

1. NEVER rely on AI memory.
2. "Difficult to verify" is NOT acceptable.
3. Book chapters need enhanced verification.
4. Cross-check similar references.

These four rules are the actual protocol. The agent reads them, the LLM is bound by them, and the lint catches violations via `scripts/check_v3_7_3_three_layer_citation.py`.

## The 5-type taxonomy

`integrity_verification_agent.md:35-65` then enumerates the **5 hallucination types**: TF, PAC, IH, PH, SH. Module 09 implements the detection logic. For Module 06 we focus on the gate plumbing — we'll plug in the real detection in Modules 07 and 09.

## The Lin et al. (2020) case study

The agent file includes a real-world case (lines 80–110) — a Mashup Fabrication that escaped 3 rounds of integrity checking in the project's own paper. This is **post-mortem material in the prompt**. The reason: the LLM (and the human reader) learn from concrete failure stories better than from abstract rules.

When you build your own gate, find one or two real failures from your domain and write them into the agent file. They're more pedagogically effective than another rule.

## Gate behavior in `pipeline_state_machine.md`

Read `academic-pipeline/references/pipeline_state_machine.md` for the precise gate semantics. Key rules:

- A FAIL verdict triggers a retry loop, max 3 rounds.
- A user override with logged rationale is allowed for SUSPECTED modes, but only at Stage 2.5 — Stage 4.5 is zero-tolerance.
- The integrity report becomes part of the Material Passport (Module 10).
- Observer agents (collaboration_depth_agent) are explicitly **skipped** at integrity gates — they would dilute the binary nature of the verdict.

## What `mini-ars` keeps

- Gate after Stage 2 (WRITE in real ARS; "Synthesis" in `mini-ars`).
- Three-mode subset (M2, M4, M7).
- Pass / Fail / Override / Acknowledgment.
- Structured report.

What it skips (for now):

- Multi-stage gates (2.5 AND 4.5).
- WebSearch citation verification (Module 09).
- Cross-model spot-check (out of scope).
- Material Passport integration (Module 10).
