# Module 13 — Orchestrator: the State Machine

> Time: ~4 hours. Goal: tie everything together — build a 3-stage state machine that detects intent, dispatches skills, runs gates, and writes ledger entries on every transition.

## The orchestrator's discipline

`academic-pipeline/agents/pipeline_orchestrator_agent.md:9-11`:

> **You do not perform substantive work.** You do not write papers, conduct research, review papers, or verify citations. You are only responsible for: detection, recommendation, dispatching, transitions, tracking, and **checkpoint management**.

Seven verbs. The orchestrator is a pure choreographer. Every line of orchestrator code that drifts into doing the work is technical debt — by definition, because the agents *can* do the work and the orchestrator's role is to invoke them at the right time.

## The 3-stage state machine for `mini-ars`

Real ARS has 10 stages. We collapse to 3:

```mermaid
stateDiagram-v2
    [*] --> RESEARCH
    RESEARCH --> WRITE : phase1 artifact valid
    WRITE --> INTEGRITY : phase3 synthesis emitted
    INTEGRITY --> FINALIZE : verdict PASS|OVERRIDDEN<br/>+ user ACK
    INTEGRITY --> WRITE : verdict FAIL<br/>(max 3 retries)
    FINALIZE --> [*]
```

State transitions:

- **`RESEARCH → WRITE`** — Module 05's pipeline (topic_scoper → bibliography → synthesist) runs. Phase artifacts validated.
- **`WRITE → INTEGRITY`** — Module 06/07's integrity gate runs the 7-mode checklist.
- **`INTEGRITY → FINALIZE`** — only after user `ACK`. Refused if verdict is FAIL.
- **`INTEGRITY → WRITE`** — retry loop (max 3); on retry exhaustion, fail loudly.
- **`FINALIZE`** — the no-op "publish" step. Stamps the passport `verification_status: VERIFIED`.

Every transition emits a Material Passport boundary entry (Module 10), so the run is resumable.

## Intent detection

Read `pipeline_orchestrator_agent.md:22-40`:

| User Intent Keywords | Entry Stage |
|---|---|
| Research, search materials, literature review | Stage 1 (RESEARCH) |
| Write paper, compose, draft | Stage 2 (WRITE) |
| I have a paper, verify citations | Stage 2.5 (INTEGRITY) |
| Revise, reviewer feedback | Stage 4 (REVISE) |
| Format, LaTeX, DOCX, PDF | Stage 5 (FINALIZE) |
| Full workflow, end-to-end | Stage 1 (full pipeline) |
| `resume_from_passport=<hash>` | Resume Mode |

The detection is regex-based. Real ARS uses keyword matching with explicit non-trigger rules:

> User brings a paper and requests "review" → go to Stage 2.5 (INTEGRITY) first, then Stage 3 (REVIEW). Cannot jump directly to Stage 3.

For `mini-ars` we ship 4 entry points (research / integrity / finalize / resume) — enough to demonstrate the pattern, not enough to grow into ARS.

## Dispatch is not invocation

A critical distinction. When the orchestrator decides "run the synthesist," it doesn't *call* the synthesist directly. It writes the dispatch decision to a structured artifact (a "dispatch envelope"), and the runtime invokes the synthesist with that envelope. For `mini-ars` we collapse this — the orchestrator is Python and the agents are Python — but the distinction matters because:

1. The dispatch decision is auditable (logged before invocation).
2. Replay is possible (re-run the dispatch from the envelope).
3. The orchestrator stays language-neutral (the envelope is JSON, not a Python callable).

## The mid-entry routing rule

`pipeline_orchestrator_agent.md` enforces:

> User brings a paper and requests "review" → go to Stage 2.5 (INTEGRITY) first, then Stage 3 (REVIEW) after passing. Cannot jump directly to Stage 3 (unless user can provide a previous integrity verification report).

For `mini-ars`: a user who says "I have a synthesis already; finalize it" — the orchestrator routes to INTEGRITY first, not FINALIZE. The "cannot skip the gate" rule is encoded in the routing, not in the gate itself. (The gate would catch it; routing catches it earlier and cheaper.)

## Resume

When the user invokes `mini-ars/orchestrator/orchestrator.py resume --passport <path> --hash <h>`:

1. Validate hash format.
2. Acquire passport lock.
3. Find boundary with matching hash.
4. Check no prior resume (Module 10's double-resume check).
5. Append resume entry.
6. Read `boundary.next` to determine where to pick up.
7. Continue execution from that stage.

Module 10 already built the resume mechanics. Module 13 wires them into the dispatcher.

## The retry-and-fail-loudly pattern

INTEGRITY → WRITE retry has a max count. Real ARS uses 3 (`academic-pipeline/SKILL.md` integrity section). After 3 failed retries:

- The orchestrator does **not** silently advance. It emits a `RETRY_EXHAUSTED` event into the passport.
- The pipeline halts.
- The user can override (with logged rationale) or give up.

The discipline: silent advancement is worse than failure. Failure is recoverable; bad output is not.

## Common pitfalls

- **Orchestrator that "helps" by patching artifacts.** The orchestrator does not edit Phase N output to fix Phase N+1's complaints. That's the producer's job.
- **State in memory only.** If the orchestrator crashes mid-stage, the only state recovery is via the passport. Write to the passport before continuing, not after.
- **Implicit dispatch.** If you can't print the dispatch envelope (mode + agent + inputs), you can't audit it. Make it explicit.
- **Auto-acknowledged integrity gate.** The whole point of `ACK` is friction. Bypass it and the gate becomes theater.
- **Routing keywords as the only mechanism.** Real users say things keyword tables don't cover. Add an explicit fallback: "I don't recognize the intent — please pick one of these stages or explain what you'd like."

## What you'll build

A 3-stage state machine orchestrator with:

- **Intent detection** — regex over user input → entry stage.
- **Dispatcher** — invokes the Module 05 pipeline + Module 07's gate + a tiny FINALIZE step.
- **Passport integration** — every transition writes a boundary entry (Module 10).
- **Retry budget** — max 3 INTEGRITY→WRITE retries.
- **Resume** — `--resume --passport <p> --hash <h>` picks up from the boundary.
- **CLI** — `orchestrator.py run "topic"` and `orchestrator.py resume ...`.

Tests:
- Happy path: RESEARCH → WRITE → INTEGRITY → ACK → FINALIZE.
- Integrity failure → producer retry → success on second pass.
- Retry exhaustion → halt with `RETRY_EXHAUSTED`.
- Resume from a mid-run boundary continues at the right stage.
