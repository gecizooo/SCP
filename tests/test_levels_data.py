"""A Keter feletti szintek adatainak integritástesztjei."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEVELS_FILE = ROOT / "data" / "levels.json"


def load() -> list[dict]:
    return json.loads(LEVELS_FILE.read_text(encoding="utf-8"))["levels"]


def test_levels_order_and_names():
    levels = load()
    assert len(levels) == 6
    assert [level["name"] for level in levels] == [
        "Fidra", "Didra", "Sidra", "Asidra", "Kadria", "Daria"
    ]
    assert [level["rank"] for level in levels] == list(range(7, 13))
    assert [level["tier"] for level in levels] == [
        f"Keter+{index}" for index in range(1, 7)
    ]


def test_levels_have_explanations_and_examples():
    levels = load()
    for level in levels:
        assert {
            "code", "name", "rank", "tier", "summary", "explanation",
            "containment", "warning", "example",
        } <= set(level)
        assert level["summary"]
        assert len(level["explanation"]) >= 2
        assert level["containment"]
        assert level["warning"]
        assert level["example"]
        assert level["code"] == level["name"].upper()


def test_levels_meta_is_fictional():
    meta = json.loads(LEVELS_FILE.read_text(encoding="utf-8"))["meta"]
    assert "Fidra" in meta["subtitle"]
    assert "Daria" in meta["subtitle"]
    assert "nem hivatalos" in meta["disclaimer"]
