# Module 12 — Plugin Packaging

> Time: ~3 hours. Goal: package `mini-ars` as an installable Claude Code plugin — manifest, marketplace entry, slash command, and a SessionStart announce hook.

## Why packaging matters

Up to Module 11 you have working skills, schemas, agents, tests. They live in a folder on disk. To use them, you'd have to `cd` to the folder, symlink directories into `~/.claude/skills/`, and remember which commands trigger which mode.

Packaging is what turns that pile into a one-line install:

```text
/plugin marketplace add <your-org>/mini-ars
/plugin install mini-ars
```

That's what `Imbad0202/academic-research-skills` ships at v3.7.0+. The repo gains four top-level surfaces — `.claude-plugin/`, `commands/`, `agents/`, `hooks/` — plus a `skills/` symlink dir. No existing skill files change. The packaging is *additive*.

## The four surfaces

```mermaid
flowchart TD
    Manifest[".claude-plugin/<br/>plugin.json + marketplace.json"]
    Cmds["commands/<br/>ars-*.md slash commands"]
    Agents["agents/<br/>relative symlinks to chosen agents"]
    Hooks["hooks/<br/>hooks.json + scripts/announce.sh"]
    Skills["skills/<br/>relative symlinks to skill dirs"]

    Plugin["Claude Code plugin install:<br/>/plugin install mini-ars"]

    Plugin --> Manifest
    Plugin --> Cmds
    Plugin --> Hooks
    Plugin --> Skills
    Plugin --> Agents

    classDef surface fill:#e6f4ff,stroke:#1677ff
    class Manifest,Cmds,Agents,Hooks,Skills surface
```

### `.claude-plugin/plugin.json`

The plugin manifest. Mirrors `academic-research-skills/.claude-plugin/plugin.json`:

```json
{
  "name": "mini-ars",
  "version": "0.1.0",
  "description": "Pedagogical mini-version of Academic Research Skills.",
  "author": { "name": "<your name>", "url": "https://github.com/..." },
  "license": "CC-BY-NC-4.0",
  "keywords": ["research", "education", "ars-course"]
}
```

### `.claude-plugin/marketplace.json`

The marketplace listing. Mirrors `academic-research-skills/.claude-plugin/marketplace.json`:

```json
{
  "name": "mini-ars",
  "owner": { "name": "<you>", "url": "https://github.com/..." },
  "description": "Mini-ARS marketplace.",
  "plugins": [
    {
      "name": "mini-ars",
      "source": "./",
      "description": "1 skill, 3 modes, the full mini-ARS scaffold.",
      "version": "0.1.0",
      "license": "CC-BY-NC-4.0"
    }
  ]
}
```

The two files together let a single GitHub repo serve both the marketplace listing *and* the plugin source.

### `commands/<slug>.md`

Each slash command is one Markdown file with frontmatter:

```markdown
---
description: Generate a 3-section research brief.
model: sonnet
---

Trigger the `research-brief` skill in `quick` mode.

Mode reference: `MODE_REGISTRY.md` § research-brief.
Skill entry: `research-brief/SKILL.md`.
```

Real ARS pins `model: opus` for `full` and `revision-coach`, `sonnet` for the other 8 (never haiku). The choice is documented in `docs/PERFORMANCE.md`. For `mini-ars` we'll use `sonnet` across the board.

### `hooks/hooks.json`

The SessionStart hook from `academic-research-skills/hooks/hooks.json`:

```json
{
  "hooks": {
    "SessionStart": [
      {
        "hooks": [
          { "type": "command", "command": "bash \"${CLAUDE_PLUGIN_ROOT}/scripts/announce-loaded.sh\"" }
        ]
      }
    ]
  }
}
```

Plus a small Bash script (`scripts/announce-loaded.sh`) that prints the available commands. ARS's announce script is bash-3.2-compatible — runs on macOS stock `/bin/bash` without `brew install bash`. The reason: many users haven't upgraded bash. Compatibility is part of "package for one-line install."

### `skills/` symlinks

The plugin loader picks up skills in `skills/`. To keep one source of truth, we use relative symlinks:

```
mini-ars/
└── skills/
    └── research-brief → ../research-brief
```

A symlink, not a copy. If you copy, you have two divergent versions.

## What "one-line install" buys you

- **Distribution** — anyone with Claude Code can install from a GitHub URL.
- **Versioning** — `version` in plugin.json + `semver` per release. Users pin.
- **Discoverability** — `/plugin marketplace list` shows your plugin alongside others.
- **Conventional commands** — `/mini-brief` is shorter than typing the trigger keyword.

The cost: ~50 lines of JSON + Markdown + one Bash script. Tiny.

## Path-quoting trap

The real ARS Phase 2.2 codex review caught a P2 finding: unquoted `${CLAUDE_PLUGIN_ROOT}` breaks installs at paths containing spaces. The fix is the quoting you see in `hooks.json` above: `"bash \"${CLAUDE_PLUGIN_ROOT}/scripts/announce.sh\""`. Same trap in your hook script: every variable expansion gets double-quoted.

## Bash 3.2 compatibility

macOS ships `/bin/bash` 3.2 by default (GPL3 reasons). Bash 4+ features that *don't* work:

- `${var^^}` uppercase conversion
- Associative arrays (`declare -A`)
- `mapfile` / `readarray`
- `${BASH_SOURCE[@]}` indexing in some contexts

Writing announce scripts in POSIX-compatible bash (no `[[ ]]` inside arrays, no associative maps) lets users on stock macOS install without `brew install bash`.

## Common pitfalls

- **`skills/` as a copy.** Two sources of truth diverge instantly.
- **Unquoted `${CLAUDE_PLUGIN_ROOT}`.** Breaks paths with spaces. Always quote.
- **Bash 4 features in announce script.** Fails silently for many macOS users.
- **Pinning model: haiku.** ARS policy is "never haiku" — too small for the synthesis quality the skills expect. Use sonnet or opus.
- **Marketplace name ≠ plugin name.** Confuses the discovery flow. Keep them aligned.

## What you'll build

- `.claude-plugin/plugin.json` + `marketplace.json` for `mini-ars`.
- `commands/mini-brief.md` — one slash command for the `research-brief.quick` mode.
- `hooks/hooks.json` + `scripts/announce-loaded.sh` — SessionStart announce.
- `skills/research-brief → ../research-brief` symlink.
- A JSON lint that validates the manifest shape.
- Tests confirming the manifest validates and all referenced files exist.
