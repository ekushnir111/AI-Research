# Walkthrough — `.claude-plugin/`, `commands/`, and `hooks/` in real ARS

## `.claude-plugin/plugin.json`

Open it. ~15 lines. Notice:

- `version` is semver and matches the `metadata.version` in each skill's frontmatter.
- `license: CC-BY-NC-4.0` — the same license as the rest of the repo.
- `keywords` is what the marketplace search indexes.
- No `dependencies` block. Plugins are flat; coupling between plugins is intentional friction.

## `.claude-plugin/marketplace.json`

Also ~15 lines. The `plugins` array could list multiple — but ARS keeps it 1:1 (one plugin per marketplace) for simplicity. The `source: "./"` says "fetch the plugin source from this same repo."

The pattern: **one repo serves both marketplace listing and plugin source**. Add `Imbad0202/academic-research-skills` to your marketplaces, and `/plugin install academic-research-skills` works. There is no separate hosting.

## `commands/ars-full.md`

Read it:

```markdown
---
description: ARS full pipeline — research → write → review → revise → finalize
model: opus
---

Trigger the `academic-pipeline` orchestrator ...
```

Three things:

1. **`model: opus`** — pinned at the command level. Opus is the right model for orchestration depth.
2. **The body is two sentences pointing at the registry.** No prose duplication — the command is a thin shim that dispatches into the skill.
3. **`description`** — the one-line shown in `/plugin commands list`.

Compare to `commands/ars-citation-check.md`, which is `model: sonnet` — citation-check is mechanical, sonnet is sufficient.

## `commands/ars-mark-read.md` and `ars-unmark-read.md`

These are not LLM commands — they invoke a Python script (`scripts/ars_mark_read.py`) directly. Slash commands can wrap arbitrary CLIs, not just dispatch to skills. Useful for "operational" commands like "mark this passport as read."

## `hooks/hooks.json`

```json
{
  "hooks": {
    "SessionStart": [
      {
        "hooks": [
          { "type": "command", "command": "bash \"${CLAUDE_PLUGIN_ROOT}/scripts/announce-ars-loaded.sh\"" }
        ]
      }
    ]
  }
}
```

The `SessionStart` source triggers when a new Claude Code session begins. The announce script runs and injects an `additionalContext` (per the Claude Code hook spec) into the LLM's first turn. The injection lists: 10 slash commands + 3 plugin agents + token-budget pointer.

Two more source values exist (`startup`, `clear`, `resume`, `compact`). Real ARS treats `startup` and `clear` as full-announce; `resume` and `compact` as one-line ack (to avoid burning context).

## `scripts/announce-ars-loaded.sh`

About 50 lines of bash 3.2-compatible script. It writes a Markdown block to stdout, which Claude Code captures and injects. The block looks roughly like:

```
ARS plugin loaded.

Available commands:
  /ars-full          ARS full pipeline (opus)
  /ars-plan          Socratic paper planning (opus)
  /ars-lit-review    Annotated bibliography (sonnet)
  ...

Token budget for full pipeline: ~$4–6.
```

## `skills/` symlinks

```bash
$ ls -la skills/
academic-paper             -> ../academic-paper
academic-paper-reviewer    -> ../academic-paper-reviewer
academic-pipeline          -> ../academic-pipeline
deep-research              -> ../deep-research
```

Relative symlinks. `../academic-paper`, not `/Users/...`. This makes the repo portable — clone anywhere, the links still resolve.

## The Phase 2.2 review-and-tune trail

The README v3.7.0 entry mentions:

> Phase 2.2 scope reduction: a SubagentStop → run_codex_audit.sh codex audit hook was scoped out for v3.7.0 due to a contract gap (the SubagentStop payload carries no stage/deliverable info, so the wrapper would have to half-infer required arguments) and an invoker-class boundary.

The pattern: ARS *almost* shipped a deeper hook integration. The review surfaced a contract gap; the team scoped it out and deferred. The discipline is: ship the manifest + commands + announce hook (Phase 1 + 2.1 + 2.2); leave subagent-stop hooks for when the contract supports them. This is the "ship the simple piece; document the deferred piece" pattern that recurs across ARS.

## What `mini-ars` skips

- Multiple commands (we'll ship just one).
- Multi-tier model routing (we use `sonnet` everywhere).
- A real bash 3.2 announce script (we'll write a minimal one).
- Agent-level packaging (no top-level `agents/` symlinks — the agents live inside the skill).
