# Quick checks — Module 02

## 1. Why don't agent files have `description: "... Triggers on: ..."` like skills do?

<details>
<summary>Answer</summary>

Agents are not routed by the user-facing dispatcher. They are dispatched *internally* from a skill body using Claude Code's `Task` tool — the skill body picks the agent by name. So the description string in an agent file is for human readers (documentation), not for trigger matching. That's why agent frontmatter is much smaller than skill frontmatter.
</details>

## 2. What problem does the Phase Boundary block exist to solve?

<details>
<summary>Answer</summary>

Scope inflation. Without it, an agent given a vague enough request will "helpfully" do its caller's job too — drafting downstream artifacts ahead of time, simulating other agents' personas, or producing content tagged for phases it isn't responsible for. Issue #133 in the real ARS repo documents the specific failure: a Phase 1 agent generated Phase 2 deliverables silently. v3.9.2 closed the prompt-layer gap with the Phase Boundary block; `scripts/check_pipeline_integrity.py` adds a post-hoc detector.
</details>

## 3. Why the literal phrasing `IRON RULE` instead of "important rule" or just "don't"?

<details>
<summary>Answer</summary>

Two reasons. First, it's grep-able — CI lints can confirm an Anti-Patterns block contains at least one `IRON RULE` marker. Second, it raises the LLM's prior on compliance: weak phrasing ("try to avoid…") gets ignored, where strong, capitalized markers carry through generation. Pick a phrasing convention, write it down once in a CONTRIBUTING.md, and lint it everywhere.
</details>

## 4. The course's `topic_scoper_agent` uses a 3-dimension FNR framework instead of FINER's 5. Is that a lesser version of FINER?

<details>
<summary>Answer</summary>

It's a smaller version of FINER for the same purpose, dropped down to a tractable size for a pedagogical toy. The architectural point is identical: a rubric encoded in prose, applied during generation, scored, and gated by a minimum threshold. ARS production agents pick more dimensions because they answer more decisions. For `mini-ars` at toy scale, fewer dimensions is correct — the goal is to internalize the pattern, not to ship a publishable paper.
</details>

## 5. Could the Process section be replaced by Python code?

<details>
<summary>Answer</summary>

In principle yes; in practice no. The Process steps are written in *imperative natural language* because that's the LLM's native instruction format. Python pseudocode would either be ignored (the LLM doesn't run it) or interpreted as an example (the LLM would generate similar code instead of executing the intent). The point of Markdown-as-program is that the executor (the LLM) and the reviewer (the human) read the same artifact in the same way. Switching to Python optimizes neither.
</details>
