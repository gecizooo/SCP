"""Az SCP-GU szekció adatainak integritástesztjei."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GU_FILE = ROOT / "data" / "gu.json"


def load() -> list[dict]:
    return json.loads(GU_FILE.read_text(encoding="utf-8"))["gus"]


def test_gu_count_and_identifiers():
    entries = load()
    assert len(entries) == 265
    assert [item["code"] for item in entries] == [
        f"SCP-GU-{index:03d}" for index in range(1, 266)
    ]
    assert [item["order"] for item in entries] == list(range(1, 266))
    assert len({item["name"] for item in entries}) == 265
    assert len({item["slug"] for item in entries}) == 265
    assert all(item["slug"] == item["code"].lower() for item in entries)


def test_gu_class_distribution():
    entries = load()
    counts = {
        name: sum(item["danger_class"] == name for item in entries)
        for name in ("Safe", "Euclid", "Keter")
    }
    assert counts == {"Safe": 79, "Euclid": 71, "Keter": 115}


def test_gu_required_fields_and_links():
    entries = load()
    codes = {item["code"] for item in entries}
    for item in entries:
        assert {
            "code", "name", "alias", "category", "effect", "usage", "origin",
            "quote", "danger_class", "status", "description", "benefits",
            "instructions", "notes", "related", "order", "slug",
            "gu_rank", "gu_path", "gu_chapter",
        } <= set(item)
        assert item["danger_class"] in {"Safe", "Euclid", "Keter"}
        assert len(item["description"]) >= 3
        assert len(item["benefits"]) >= 3
        assert len(item["instructions"]) >= 3
        assert len(item["notes"]) >= 2
        assert set(item["related"]) <= codes
        assert item["code"] not in item["related"]


def test_gu_source_and_sample_names():
    entries = load()
    names = {item["name"] for item in entries}
    assert "Moonlight Gu" in names
    assert "Spring Autumn Cicada" in names
    assert "Thieves Den" in names
    meta = json.loads(GU_FILE.read_text(encoding="utf-8"))["meta"]
    assert "reverend-insanity.fandom.com" in meta["source"]
    assert "Reverend Insanity" in meta["disclaimer"]
