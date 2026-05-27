# Module 06 — Quality Gates: Machine + Human Acknowledgment

> Time: ~3 hours. Goal: insert a Stage 2.5-style integrity gate into the pipeline that runs a 3-mode subset of the ARS failure-mode checklist and refuses to advance without explicit user acknowledgment.

## The single load-bearing idea

Quality is not asked for. It is **gated**.

Asking the LLM "are you confident?" is theatre. The LLM will say yes. Asking the user "looks good?" without showing them what to look at is theatre. They will also say yes.

A real gate has three parts:

1. **Machine verification** — deterministic checks that produce a structured report.
2. **Report presentation** — the report is shown to the user with the *evidence*, not just the verdict.
3. **Explicit acknowledgment** — the pipeline does not advance until the user types something specific. Implicit consent (silence, "ok", "yeah") doesn't count.

ARS calls the integrity gate at Stage 2.5 (and again, harder, at Stage 4.5). It cannot be skipped. The user can override it, but every override is logged.

## The 7-mode failure checklist

`academic-pipeline/references/ai_research_failure_modes.md` is the canonical taxonomy:

| Mode | Pattern | Detection |
|---|---|---|
| M1 | Implementation bug passing AI self-review | Cross-tool execution |
| M2 | Hallucinated citation | WebSearch verification of every reference |
| M3 | Hallucinated experimental result | Statistical sanity + reproducibility check |
| M4 | Shortcut reliance | Source-tier check, depth-of-evidence audit |
| M5 | Implementation bug reframed as novel insight | Methodology vs. result alignment |
| M6 | Methodology fabrication | Compare claimed method against actual execution |
| M7 | Frame-lock at early pipeline stage | DA concession threshold + Mentor health monitor |

For `mini-ars`, you'll implement a 3-mode subset (M2, M4, M7). Module 07 expands to the full 7.

## What the gate report looks like

```mermaid
flowchart TD
    Pipe[Pipeline reaches gate]
    Run["Run M2 + M4 + M7 checks"]
    Verdict{Verdict}
    Pass[Emit integrity_report.md<br/>PASS]
    Fail[Emit integrity_report.md<br/>FAIL with mode list]
    Ack[Wait for user 'ACK']
    NoAck[Halt pipeline]
    Next[Advance to next stage]
    Fix[Return to producing agent<br/>max 3 retries]

    Pipe --> Run --> Verdict
    Verdict -- All modes CLEAR --> Pass --> Ack
    Verdict -- Any mode SUSPECTED --> Fail --> Fix
    Ack -- User types ACK --> Next
    Ack -- Anything else --> NoAck

    classDef gate fill:#fff4e6,stroke:#d48806,stroke-width:2px
    class Pass,Fail gate
```

Three states per mode:

- `CLEAR` — the check ran and found no issue.
- `SUSPECTED` — the check found a potential issue. Pipeline halts; producer agent re-runs.
- `INSUFFICIENT_EVIDENCE` — the check could not run (e.g., no internet for citation verification). For Modes 1/3/5/6 this is a soft fail; for Modes 2/7 it can advance with user override.

The integrity report is itself a structured artifact — schema in `mini-ars/contracts/integrity_report.schema.json`.

## Why acknowledge?

It's tempting to auto-advance when all modes are CLEAR. ARS doesn't. The reason is that **CLEAR is what the machine says; the user's job is to look at the evidence anyway**. The acknowledgment is the friction that makes the user actually read the report. Without it, the report becomes a printout nobody opens.

This is the human-in-the-loop principle as a structural decision, not a slogan.

## Override and log

Real ARS allows a manual override with logged reasoning:

```yaml
overrides:
  - mode: M2
    verdict: SUSPECTED
    user_decision: ACCEPT
    rationale: "S03 fails Semantic Scholar verification but I have the paper in my Zotero — citation is real, S2 just doesn't index it."
    user: "username"
    at: "2026-05-26T14:30:00Z"
```

Logged overrides are part of the Material Passport (Module 10). They become evidence in the AI Self-Reflection Report at Stage 6.

For `mini-ars`, the override is simpler: the user runs `python integrity_gate.py --override M2 --rationale "..."`. The override is appended to the report; the pipeline advances.

## How to write a check

Each check is a small Python function:

```python
def check_m2(brief: dict, sources: list[dict]) -> dict:
    """M2 — Hallucinated citation. Look for placeholder text or missing fields."""
    suspicious = []
    for s in sources:
        if "<<unverified>>" in s["citation"]:
            suspicious.append({"id": s["id"], "reason": "placeholder marker"})
        if not s.get("citation").startswith(tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ")):
            suspicious.append({"id": s["id"], "reason": "citation doesn't start with capital"})
    return {
        "mode": "M2",
        "verdict": "SUSPECTED" if suspicious else "CLEAR",
        "findings": suspicious,
    }
```

The check returns a structured `mode_result`. The gate aggregates results into the integrity report.

## Common pitfalls

- **Auto-acknowledging on CLEAR.** Defeats the purpose.
- **Verdict without findings.** "FAIL" without telling the user what failed is useless. Findings are the contract.
- **Checks that are too smart.** Mode checks should be deterministic. If a check needs to "think", it's not a check — it's another agent. Split it out.
- **Treating override as exception.** Override is *part* of the workflow, expected for some legitimate cases. The log makes it auditable. Don't try to engineer it away.

## What you'll build

- `mini-ars/contracts/integrity_report.schema.json` — schema for the report.
- `mini-ars/scripts/integrity_gate.py` — runs M2 + M4 + M7 checks on the pipeline outputs.
- A CLI: `python integrity_gate.py --run path/to/pipeline-out --report path/to/report.md` and `python integrity_gate.py --ack path/to/report.md` and `--override M2 --rationale "..."`.
- Tests covering pass, fail, override, and replay.
