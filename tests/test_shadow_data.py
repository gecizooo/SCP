"""Az SCP-SHADOW (Shadow Slave) szekció integritástesztjei."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHADOW_FILE = ROOT / "data" / "shadow.json"


def load() -> list[dict]:
    return json.loads(SHADOW_FILE.read_text(encoding="utf-8"))["shadow"]


def test_shadow_count_and_identifiers():
    entries = load()
    assert len(entries) == 1000
    assert [item["code"] for item in entries] == [
        f"SCP-SHADOW-{index:03d}" for index in range(1, 1001)
    ]
    assert [item["order"] for item in entries] == list(range(1, 1001))
    assert len({item["name"] for item in entries}) == 1000
    assert len({item["slug"] for item in entries}) == 1000
    assert all(item["slug"] == item["code"].lower() for item in entries)


def test_shadow_class_and_category_distribution():
    entries = load()
    counts = {
        name: sum(item["danger_class"] == name for item in entries)
        for name in ("Safe", "Euclid", "Keter")
    }
    assert counts == {"Safe": 200, "Euclid": 500, "Keter": 300}

    categories = {
        name: sum(item["category"] == name for item in entries)
        for name in {
            "Aspect", "Aspect képesség", "Attribútum", "Hiba", "Legacy",
            "Memory", "Echo", "Árnyék", "Nightmare", "Birodalom / lény",
        }
    }
    assert categories == {
        "Aspect": 100, "Aspect képesség": 100, "Attribútum": 100,
        "Hiba": 100, "Legacy": 100, "Memory": 100, "Echo": 100,
        "Árnyék": 100, "Nightmare": 100, "Birodalom / lény": 100,
    }


def test_shadow_required_fields_and_links():
    entries = load()
    codes = {item["code"] for item in entries}
    for item in entries:
        assert {
            "code", "name", "alias", "category", "effect", "usage", "origin",
            "quote", "danger_class", "status", "description", "benefits",
            "instructions", "notes", "related", "order", "slug",
        } <= set(item)
        assert item["danger_class"] in {"Safe", "Euclid", "Keter"}
        assert item["category"]
        assert item["effect"]
        assert item["usage"]
        assert item["origin"]
        assert item["quote"]
        assert len(item["description"]) >= 3
        assert len(item["benefits"]) >= 3
        assert len(item["instructions"]) >= 3
        assert len(item["notes"]) >= 2
        assert set(item["related"]) <= codes
        assert item["code"] not in item["related"]


def test_shadow_source_and_topics():
    entries = load()
    blob = " ".join(
        " ".join([item["name"], item["effect"], *item["description"]])
        for item in entries
    ).casefold()
    for topic in (
        "shadow slave", "nightmare", "aspect", "flaw", "memory", "echo",
        "saint", "serpent", "weaver", "dream realm", "soul flame",
    ):
        assert topic in blob, topic
    meta = json.loads(SHADOW_FILE.read_text(encoding="utf-8"))["meta"]
    assert "Shadow Slave" in meta["disclaimer"]
    assert "Nightmare Spell" in meta["source"]
