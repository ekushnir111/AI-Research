# Quick checks — Module 05

## 1. Why does ARS enforce that an agent can read upstream phases but only write its own?

<details>
<summary>Answer</summary>

To make the dependency graph monotonic and inspectable. Read-up / write-own is the simplest discipline that prevents both feedback loops (agent N modifying agent N-1's output) and scope inflation (agent N writing into agent N+1's directory). It maps cleanly to a topological sort of the pipeline. The Phase Boundary block expresses the discipline in prose; `scripts/check_pipeline_integrity.py` adds the post-hoc lint.
</details>

## 2. Why fixture-driven agents in tests instead of live LLM calls?

<details>
<summary>Answer</summary>

Three reasons. (1) Speed — fixture agents run in milliseconds, live calls in seconds. CI gets the full pipeline tested in <1 second; nobody wastes minutes per build. (2) Determinism — fixtures produce the same output every run, so test failures are real failures, not flakes. (3) Cost — every CI run that calls an LLM costs money; fixture-driven CI is free. Live generation is gated separately, via a calibration runner with a small gold set.
</details>

## 3. The dispatcher validates the artifact between phases. What if the upstream schema is over-permissive?

<details>
<summary>Answer</summary>

You're saved by `additionalProperties: false` + `required` lists + explicit `enum` / `pattern` constraints. An over-permissive schema would allow extra junk through, but ARS schemas are deliberately closed. If you find yourself wanting to be permissive, the rule is: tighten the schema *before* relaxing the discipline. A loose schema is technical debt that compounds at every handoff.
</details>

## 4. Stage 2 of `academic-paper` parallelizes `literature_strategist` and `visualization_agent`. Why is that safe?

<details>
<summary>Answer</summary>

Because both agents read from Phase 1 outputs (the outline) and write to *different* sub-areas of Phase 2 — there is no shared mutable state. Parallelization is safe whenever the two agents' read sets overlap freely but their write sets are disjoint. If they wrote to the same file, you'd have a race condition. The architecture makes this auditable: each agent's Phase Boundary lists its write set explicitly.
</details>

## 5. Could the dispatcher itself be replaced by an LLM?

<details>
<summary>Answer</summary>

In real ARS, yes — `pipeline_orchestrator_agent.md` *is* an LLM-driven dispatcher. The reason `mini-ars` uses Python is pedagogical: writing the choreography in Python forces you to think about phase boundaries, validation points, and error handling explicitly. Once you've internalized those, you can move them back into a prompt (and many ARS-style projects do). The architecture is the same either way; the implementation language is a deployment choice.
</details>
