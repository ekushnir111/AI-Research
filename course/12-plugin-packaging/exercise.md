# Exercise — Package `mini-ars` as a plugin

## Goal

`mini-ars/` becomes a one-line-installable Claude Code plugin.

## Steps

### 1. Plugin manifest

`mini-ars/.claude-plugin/plugin.json`:

```json
{
  "name": "mini-ars",
  "version": "0.1.0",
  "description": "Pedagogical mini-version of Academic Research Skills. Built across the ARS course.",
  "author": { "name": "<your name>", "url": "https://github.com/<you>" },
  "license": "CC-BY-NC-4.0",
  "keywords": ["research", "education", "ars-course"]
}
```

### 2. Marketplace entry

`mini-ars/.claude-plugin/marketplace.json`:

```json
{
  "name": "mini-ars",
  "owner": { "name": "<your name>", "url": "https://github.com/<you>" },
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

### 3. One slash command

`mini-ars/commands/mini-brief.md`:

```markdown
---
description: Generate a 3-section research brief (mini-ARS, quick mode).
model: sonnet
---

Trigger the `research-brief` skill in `quick` mode. Loads the `topic_scoper_agent` and emits the fixed 3-section brief.

Mode reference: `MODE_REGISTRY.md` § research-brief.
Skill entry: `research-brief/SKILL.md`.
```

### 4. Announce hook

`mini-ars/hooks/hooks.json`:

```json
{
  "hooks": {
    "SessionStart": [
      {
        "hooks": [
          { "type": "command", "command": "bash \"${CLAUDE_PLUGIN_ROOT}/scripts/announce-mini-ars.sh\"" }
        ]
      }
    ]
  }
}
```

`mini-ars/scripts/announce-mini-ars.sh` — POSIX-compatible:

```bash
#!/bin/sh
set -eu
cat <<'EOF'
mini-ARS plugin loaded (v0.1.0).

Available commands:
  /mini-brief    Generate a 3-section research brief (sonnet)

Skills:
  research-brief  3 modes — quick / socratic / lit-review

Source: https://github.com/<you>/mini-ars
EOF
```

### 5. Skills symlink

```bash
cd mini-ars
mkdir -p skills
ln -s ../research-brief skills/research-brief
```

### 6. Lint the manifest

`mini-ars/scripts/check_plugin_manifest.py`:

- Validates `plugin.json` against a schema.
- Validates `marketplace.json` against a schema.
- Confirms every `commands/*.md` has frontmatter with `description` + `model`.
- Confirms every file referenced by the hook (`scripts/announce-mini-ars.sh`) exists.
- Confirms every entry in `skills/` resolves to a real `SKILL.md`.

### 7. Tests

`mini-ars/tests/test_plugin.py`:
- Manifest schema-valid.
- Each command frontmatter valid.
- Hook script exists and is executable.
- Symlink resolves.

## Validation

```bash
python solution/scripts/check_plugin_manifest.py solution/
# → OK
```

## Stretch

Add a second command — `mini-litreview` — pointing at the `lit-review` mode. Lint should catch if it points at a non-existent mode.

## Definition of done

- The lint passes on the solution.
- `cat solution/.claude-plugin/plugin.json | python -c "import json,sys;json.load(sys.stdin)"` works.
- The announce script is bash-3.2 / POSIX-sh compatible (use `#!/bin/sh`, avoid `[[`, no associative arrays).
