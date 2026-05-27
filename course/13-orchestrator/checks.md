# Quick checks — Module 13

## 1. The orchestrator's principle is "you do not perform substantive work." Why is this load-bearing?

<details>
<summary>Answer</summary>

Because every line of orchestrator code that edits artifacts is debt by definition. The agents are the producers; the orchestrator is the conductor. When the orchestrator "helpfully" patches a phase 3 output to satisfy a phase 4 complaint, you've lost the property that artifacts are auditable per-producer. You've also coupled phases together at the orchestrator layer — which means a change to phase 4's expectations now requires a change to the orchestrator. Keep the orchestrator pure (detect, dispatch, transition, track) and the whole architecture stays composable.
</details>

## 2. Why does the orchestrator append a boundary entry to the passport on every transition?

<details>
<summary>Answer</summary>

So the run is resumable. If the orchestrator crashes between stages, the passport already records the last committed transition. The recovering session reads the ledger, finds the most recent boundary, and resumes from there. Without per-transition entries, you'd lose all state between the last commit and the crash. Real ARS goes further: the passport is also the audit trail for compliance (every override, every gate verdict, every integrity check) — the boundary entries are just one kind of entry in the same file.
</details>

## 3. Why is the integrity gate a separate step from the orchestrator?

<details>
<summary>Answer</summary>

Because gates and orchestration have different cadences. The orchestrator runs once per stage; the gate runs once per artifact. Mixing them would mean the orchestrator's pure choreographer role is contaminated with verification logic. By keeping them separate (Module 06's gate is its own CLI; the orchestrator just *invokes* it), you can run the gate independently of the orchestrator — e.g., re-verify after a manual fix. The orchestrator's job is to *decide when to run the gate*, not to *implement* it.
</details>

## 4. The retry budget is 3 — what happens on exhaustion?

<details>
<summary>Answer</summary>

The orchestrator writes `retry_status: RETRY_EXHAUSTED` to the passport and exits non-zero. It does *not* silently advance to FINALIZE. The discipline: silent advancement after exhaustion is worse than failure, because the user wouldn't know the produced artifact had unresolved integrity issues. Real ARS extends this with a "max 2 revision loops" cap at Stages 4 + 4' — after that, remaining issues become "Acknowledged Limitations" with logged rationale, not silently fixed.
</details>

## 5. Could the orchestrator be an LLM-driven agent instead of a Python state machine?

<details>
<summary>Answer</summary>

In real ARS, it is. `pipeline_orchestrator_agent.md` is an agent prompt; the LLM is the executor. We chose Python for `mini-ars` for pedagogical clarity — writing the choreography in Python forces you to encounter every transition, gate, retry, and resume decision *explicitly*. Once you've done it in Python, you can transcribe the same shape into an agent prompt: "for each stage, dispatch the skill; on gate failure, retry up to 3; write a boundary entry after each transition; on resume, find the boundary and continue." The LLM version is shorter but presupposes you already know the shape. The Python version teaches you the shape.
</details>
