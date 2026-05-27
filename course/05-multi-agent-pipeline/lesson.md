# Module 05 — Three Agents in a Row

> Time: ~4 hours. Goal: chain three agents (topic_scoper → bibliography_strategist → synthesist) into a working pipeline with phase-scoped directories, schema-validated handoffs, and a tiny dispatcher.

## Why three agents?

One agent is a function. Two agents are a function call. **Three** is the first time you encounter the pipeline failure modes:

- Cross-phase coupling — Agent 3 wants something Agent 1 produced.
- Phase boundary violations — Agent 2 "helpfully" does Agent 3's work.
- Schema drift — Agent 2's output almost-but-not-quite matches what Agent 3 expects.
- State sprawl — where do intermediate artifacts live?

ARS uses **phase-scoped directories** to solve all four:

```
project/
├── phase1_scoping/
│   └── rq_brief.md          ← Agent 1 (topic_scoper) writes here only
├── phase2_search/
│   └── bibliography.yaml    ← Agent 2 (bib_strategist) writes here only
└── phase3_synthesis/
    └── synthesis.md         ← Agent 3 (synthesist) writes here only
```

The Phase Boundary clauses you wrote in Module 02 finally have something to refer to: *real directories*. Agent 1 may write to `phase1_*/` only. Agent 2 may read `phase1_*/` and write to `phase2_*/`. Agent 3 may read `phase1_*/` and `phase2_*/` and write to `phase3_*/`.

## The dispatcher pattern

ARS's `pipeline_orchestrator_agent` is itself a prompt — but for `mini-ars` we'll build a real Python dispatcher to learn the choreography. The dispatcher's job is:

```mermaid
sequenceDiagram
    participant U as User
    participant D as Dispatcher (mini-ars)
    participant A1 as topic_scoper
    participant A2 as bibliography_strategist
    participant A3 as synthesist
    participant FS as phase dirs

    U->>D: "research X"
    D->>FS: mkdir phase1..3_*
    D->>A1: dispatch (topic="X")
    A1->>FS: write phase1_scoping/rq_brief.md
    A1-->>D: done
    D->>FS: validate phase1_scoping/rq_brief.md
    D->>A2: dispatch (read phase1_*)
    A2->>FS: write phase2_search/bibliography.yaml
    A2-->>D: done
    D->>FS: validate phase2_search/bibliography.yaml
    D->>A3: dispatch (read phase1_* + phase2_*)
    A3->>FS: write phase3_synthesis/synthesis.md
    A3-->>D: done
    D->>FS: validate phase3_synthesis/synthesis.md
    D-->>U: deliver synthesis
```

Four things to notice:

1. **Validation runs between each agent**, not just at the end. A broken artifact at phase 1 is caught before phase 2 has a chance to compound the error.
2. **Each agent gets a context that includes only its phase + upstream phases**. Agent 3 sees phases 1 and 2; Agent 1 sees nothing upstream (it's the entry).
3. **The dispatcher never edits artifacts**. It only validates them and routes. (This mirrors `pipeline_orchestrator_agent.md`: "You do not perform substantive work.")
4. **Failure at any step halts the pipeline.** Module 06 adds *quality gates* that can stop the pipeline conditionally; Module 13 turns the dispatcher into a state machine.

## Real ARS analogue

This is `academic-pipeline/agents/pipeline_orchestrator_agent.md` at toy scale. Read its first 30 lines:

> You are an academic research project manager. Your job is to coordinate the handoff between three skills (deep-research, academic-paper, academic-paper-reviewer) and one internal agent (integrity_verification_agent), ensuring the user's journey from research to final manuscript is smooth and efficient.
>
> **You do not perform substantive work.** You do not write papers, conduct research, review papers, or verify citations. You are only responsible for: detection, recommendation, dispatching, transitions, tracking, and **checkpoint management**.

The "you do not perform substantive work" line is load-bearing. The orchestrator is a pure choreographer. If it ever drafts a paragraph, the architecture has failed.

## The fixture-driven approach

For `mini-ars`, since we're not actually invoking an LLM, we'll use *fixture-driven agents* — Python stubs that take input and emit pre-recorded output. This is intentionally close to how ARS tests run: real generation is expensive and non-deterministic, so the entire pipeline is exercised with fixtures in CI and only the calibration runner uses live generation.

Your three agents in `mini-ars/scripts/agents/`:

- `topic_scoper.py` — reads a topic string, returns a research brief dict (the same shape from Module 04).
- `bibliography_strategist.py` — reads the brief, returns a list of source entries (mock).
- `synthesist.py` — reads brief + sources, returns a synthesis dict.

Each is ~30 lines. Each emits a contract-validated artifact.

## Common pitfalls

- **Combining two agents into one because "they're both about literature".** A 2-in-1 agent has two Phase Boundaries it cannot satisfy. Split them.
- **Letting Agent 3 import from Agent 1.** Agents communicate via *artifacts on disk*, not Python imports. The phase boundary is enforced by reading from the filesystem, not by Python module structure.
- **Skipping schema validation between steps.** "It worked locally" is the famous last words. Add the validate-between-steps loop now; it costs nothing and saves hours.
- **No fixture corpus.** Without fixtures, you can only test end-to-end with live generation. With fixtures, you can test each agent's contract independently in 50ms.

## What you'll build

A working `mini-ars` 3-agent pipeline:

- 3 agent Markdown files (the contracts)
- 3 Python fixtures (the deterministic stand-ins for live generation)
- 1 schema per artifact (extending Module 04's pattern)
- 1 `run_pipeline.py` dispatcher
- Tests that exercise the pipeline on a fixture topic and confirm each phase's output validates.
