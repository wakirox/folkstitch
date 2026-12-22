"""Shared compact JSON reader/writer for assets/data/levels.json."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEVELS_PATH = ROOT / "assets" / "data" / "levels.json"


def write_levels_json(data: dict, path: Path = LEVELS_PATH) -> None:
    """Write levels.json in compact form so re-running tools preserves bundle size."""
    path.write_text(
        json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
