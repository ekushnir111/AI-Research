#!/usr/bin/env python3
"""Runnable example: live mini-ars 3-agent pipeline via DeepSeek.

Usage:
    export DEEPSEEK_API_KEY="sk-..."
    python run_live_pipeline.py
    python run_live_pipeline.py --topic "AI in code review"

Optionally pipes the output into the Module 06/07 integrity gate.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from live_agents import scope, search, synthesize  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--topic",
        default="remote mentorship of early-career software engineers",
        help="topic to research",
    )
    ap.add_argument(
        "--save",
        type=Path,
        help="optional: save the 3 artifacts under <dir>/phase1..3/",
    )
    args = ap.parse_args()

    print(f"\n== topic\n{args.topic}\n")

    print("== phase 1: scoping (topic_scoper → DeepSeek)…")
    brief = scope(args.topic)
    print(json.dumps(brief, indent=2, ensure_ascii=False))

    print("\n== phase 2: bibliography (bibliography_strategist → DeepSeek)…")
    sources = search(brief)
    for s in sources:
        cite = s.get("citation", "")[:90]
        print(f"  {s.get('id')}  tier={s.get('tier')}  {s.get('relevance')}  {cite}")

    print("\n== phase 3: synthesis (synthesist → DeepSeek)…")
    synthesis = synthesize(brief, sources)
    print(json.dumps(synthesis, indent=2, ensure_ascii=False))

    if args.save:
        import yaml
        p1 = args.save / "phase1_scoping"
        p2 = args.save / "phase2_search"
        p3 = args.save / "phase3_synthesis"
        for p in (p1, p2, p3):
            p.mkdir(parents=True, exist_ok=True)
        (p1 / "rq_brief.yaml").write_text(yaml.safe_dump(brief, sort_keys=False))
        (p2 / "bibliography.yaml").write_text(yaml.safe_dump(sources, sort_keys=False))
        (p3 / "synthesis.yaml").write_text(yaml.safe_dump(synthesis, sort_keys=False))
        print(f"\n== saved phase artifacts under {args.save}/")

    print("\n== done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
