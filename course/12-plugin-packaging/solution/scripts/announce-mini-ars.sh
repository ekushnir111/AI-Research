#!/bin/sh
# announce-mini-ars.sh — SessionStart hook for the mini-ARS plugin.
# POSIX-sh compatible (no bashisms, no [[ ]], no associative arrays).
set -eu

cat <<'EOF'
mini-ARS plugin loaded (v0.1.0).

Available commands:
  /mini-brief    Generate a 3-section research brief (sonnet)

Skills:
  research-brief  3 modes — quick / socratic / lit-review

Pedagogical only. Built across the ARS course (https://github.com/Imbad0202/academic-research-skills).
EOF
