"""Az SCP-7K egyszerű katalógus adatainak integritástesztjei."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SIMPLE_FILE = ROOT / "data" / "simple_scps.json"


def load() -> list[dict]:
    return json.loads(SIMPLE_FILE.read_text(encoding="utf-8"))["scps"]


def test_simple_count_and_ids():
    scps = load()
    assert len(scps) == 4000
    assert [item["id"] for item in scps] == [str(n) for n in range(3101, 7101)]
    assert len({item["title"] for item in scps}) == 4000
    assert [item["order"] for item in scps] == list(range(1, 4001))


def test_simple_class_distribution():
    scps = load()
    counts = {
        name: sum(item["object_class"] == name for item in scps)
        for name in ("Safe", "Euclid", "Keter", "Thaumiel", "Apollyon")
    }
    assert counts == {
        "Safe": 1600, "Euclid": 1600, "Keter": 560,
        "Thaumiel": 160, "Apollyon": 80,
    }


def test_simple_required_fields():
    scps = load()
    for item in scps:
        assert {
            "id", "title", "object_class", "category", "summary",
            "containment", "status", "order",
        } <= set(item)
        assert item["object_class"] in {
            "Safe", "Euclid", "Keter", "Thaumiel", "Apollyon"
        }
        assert item["title"]
        assert item["summary"]
        assert item["containment"]
        assert item["status"]


def test_simple_meta_total_is_7000():
    meta = json.loads(SIMPLE_FILE.read_text(encoding="utf-8"))["meta"]
    assert "7000" in meta["subtitle"]
    assert "3000 teljes dosszié" in meta["disclaimer"]
