"""Pytest bootstrap for repository-root test collection.

Mirrors the real ARS conftest.py at the repo root (v3.9.4.2):
inserts the repo root into sys.path so test modules can import
local packages without installing the project.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ROOT_STR = str(ROOT)

if ROOT_STR not in sys.path:
    sys.path.insert(0, ROOT_STR)
