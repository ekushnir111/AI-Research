# Walkthrough — `pipeline_orchestrator_agent.md`

Open it. ~200 lines.

## Lines 1–11 — Role + non-substantive principle

```markdown
# Pipeline Orchestrator Agent v2.0

## Role Definition

You are an academic research project manager. Your job is to coordinate the handoff between three skills (deep-research, academic-paper, academic-paper-reviewer) and one internal agent (integrity_verification_agent)...

**You do not perform substantive work.** You do not write papers, conduct research, review papers, or verify citations. You are only responsible for: detection, recommendation, dispatching, transitions, tracking, and **checkpoint management**.
```

The principle is bolded for a reason. Every later section refers back to it. If a step in the orchestrator's process would have it *write* something other than passport/ledger metadata — it's wrong.

## Lines 15–40 — Intent Detection

The keyword table covers 6 entry points. Below it:

> **Material detection logic:**
> - User mentions "I already have..." "I've written..." "This is my..." → detect existing materials
> - User attaches a file → determine type (paper draft, review report, research notes)
> - User mentions no materials → assume starting from scratch

Material detection is **orthogonal** to intent detection. Intent says "this is what they want to do." Material says "this is what they have." The routing decision is the cross-product.

## Lines 42–48 — Mid-entry routing rules

```
- User brings a paper and requests "review" → go to Stage 2.5 (INTEGRITY) first, then Stage 3 (REVIEW) after passing
- Cannot jump directly to Stage 3 (unless user can provide a previous integrity verification report)
- When user enters mid-pipeline, check for Material Passport
```

The mid-entry rules are the *honesty primitive at the orchestrator layer*. They prevent users from bypassing gates by entering pipelining halfway through.

## Lines 50–100 — Resume Mode contract

The most intricate part. Key obligations:

1. **Acquire passport lock** — across read + check + append.
2. **Parse hash; validate format** — `^[0-9a-f]{12}$`.
3. **Locate passport file** — explicit path, default search, else ask.
4. **Find boundary by hash; check no prior resume.**
5. **Print `### Resume Acknowledged` block** with hash, source session, recovered stage, next stage.
6. **Handle `pending_decision`** — fire decision prompt before continuing.
7. **CLI overrides win** — `stage=` / `mode=` user input overrides the boundary's `next`.

The `### Resume Acknowledged` block is a *user-visible* artifact. The orchestrator prints it; the user sees it; the audit trail records it. Resume is not silent.

## Lines 130–180 — Dispatch loop

In abstract:

```
for stage in pipeline:
    if user_requests_skip(stage) and stage is overridable:
        log_skip; continue
    dispatch_skill_for(stage)
    wait_for_completion()
    run_gate_if_present(stage)
    if gate.verdict == FAIL:
        if retries < cap:
            retry; continue
        else:
            halt with RETRY_EXHAUSTED
    if stage.requires_user_confirmation:
        wait_for_ack()
    write_passport_boundary(stage, next_stage)
```

Every step is auditable: every `dispatch`, `gate`, `ack`, `boundary` writes a passport entry. The orchestrator is the *source of the audit trail*, not just the executor.

## Lines 180+ — Process Summary handoff

At Stage 6, the orchestrator hands off to the Process Summary generator, which produces the Paper Creation Process Record (a 6-dimension Collaboration Quality Evaluation). The orchestrator's job at Stage 6 is again *not substantive*: it just collects the state from the passport and dispatches the summarizer.

## What `mini-ars` includes

- Intent regex.
- 3-stage state machine.
- Dispatch (collapsed: Python function calls, not envelopes).
- Gate integration (Module 06/07).
- Passport integration (Module 10).
- Retry with max 3.
- Resume CLI.

## What `mini-ars` skips

- Material detection (we only handle "start from scratch" + "resume").
- `pending_decision` branching.
- Process Summary (Stage 6).
- Cross-model verification.
- Plug-in shipped agents at the top level (Module 12 covers that for plugin packaging).
- Active conductor (#134 in real ARS — deferred to v3.10).

The orchestrator we ship is the smallest thing that still demonstrates: detection → dispatch → gate → ack → boundary → finalize.
