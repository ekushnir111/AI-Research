# Quick checks — Module 12

## 1. Why are `skills/` entries symlinks instead of copies?

<details>
<summary>Answer</summary>

Single source of truth. A copy diverges silently — someone edits `research-brief/SKILL.md` and forgets to copy the change into `skills/research-brief/SKILL.md`. With a symlink, the change propagates by definition. ARS uses *relative* symlinks (`../research-brief`) so the repo stays portable; clone it anywhere, the link still resolves. The cost is filesystem support for symlinks — Windows users occasionally need to enable developer mode or use WSL, which is documented in real ARS's `docs/SETUP.md`.
</details>

## 2. Why does the announce script have to be bash 3.2 / POSIX-sh compatible?

<details>
<summary>Answer</summary>

macOS ships `/bin/bash` 3.2 by default (a GPL3 licensing decision Apple made years ago and hasn't reversed). Bash 4+ features — associative arrays, `${var^^}`, `mapfile` — silently fail. ARS targets this so a fresh macOS install can use the plugin without `brew install bash`. The discipline is annoying but the constraint is non-negotiable if you want one-line install across all macOS users. For `mini-ars` we wrote the script in POSIX sh (`#!/bin/sh`) which is even more portable.
</details>

## 3. The hook uses `${CLAUDE_PLUGIN_ROOT}`. Why must it be double-quoted?

<details>
<summary>Answer</summary>

Paths with spaces. If `CLAUDE_PLUGIN_ROOT=/Users/Jane Doe/.claude/plugins/mini-ars` and you write `bash ${CLAUDE_PLUGIN_ROOT}/scripts/announce.sh`, the shell splits the path at the space and bash sees three arguments. Double-quotes preserve the path. ARS's Phase 2.2 codex review caught this exact P2 issue — unquoted `${CLAUDE_PLUGIN_ROOT}` breaks installs on macOS where the user's name has a space. The lesson: external code-review surfaces issues your local tests don't because your dev machine has a path with no spaces.
</details>

## 4. Why pin `model: sonnet` (or `opus`, or `inherit`) per command instead of letting Claude Code pick?

<details>
<summary>Answer</summary>

Different commands need different model tiers. Real ARS pins `opus` for `full` and `revision-coach` (orchestration depth, review interpretation) — sonnet wouldn't carry the long-context dependencies. It pins `sonnet` for the other 8 (mechanical formatting, citation conversion). It pins `inherit` for the three plugin-shipped agents (so an Opus session keeps Opus agents instead of being downgraded). Letting the user/session pick would either waste tokens (always-opus) or under-resource the orchestration (always-sonnet). Pinning per command is the cost-quality trade-off made explicit.
</details>

## 5. The plugin manifest is ~15 lines. Why so small?

<details>
<summary>Answer</summary>

Plugin manifests describe *what is shipped*, not *what it does*. The "what it does" is the SKILL.md body, the agents, the commands, the README. The manifest is just enough to install, version, license, and discover. ARS keeps it minimal: name, version, description, author, license, keywords. No build configuration, no dependency tree, no test harness. Plugins are flat by design — coupling is intentional friction. If you find your plugin manifest growing past 30 lines, ask whether you're encoding behavior that belongs in a SKILL.md or a hook script.
</details>
