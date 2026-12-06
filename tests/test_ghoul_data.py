"""Az SCP-GHOUL szekció adatainak integritástesztjei."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GHOUL_FILE = ROOT / "data" / "ghouls.json"


def load() -> list[dict]:
    return json.loads(GHOUL_FILE.read_text(encoding="utf-8"))["ghouls"]


def test_ghoul_count_and_identifiers():
    entries = load()
    assert len(entries) == 100
    assert [item["code"] for item in entries] == [
        f"SCP-GHOUL-{index:03d}" for index in range(1, 101)
    ]
    assert [item["order"] for item in entries] == list(range(1, 101))
    assert len({item["name"] for item in entries}) == 100
    assert len({item["slug"] for item in entries}) == 100
    assert all(item["slug"] == item["code"].lower() for item in entries)


def test_ghoul_class_distribution():
    entries = load()
    counts = {
        name: sum(item["danger_class"] == name for item in entries)
        for name in ("Safe", "Euclid", "Keter")
    }
    assert counts == {"Safe": 26, "Euclid": 38, "Keter": 36}


def test_ghoul_required_fields_and_links():
    entries = load()
    codes = {item["code"] for item in entries}
    for item in entries:
        assert {
            "code", "name", "alias", "category", "effect", "usage", "origin",
            "quote", "danger_class", "status", "description", "benefits",
            "instructions", "notes", "related", "order", "slug",
            "rc_type", "threat_rating",
        } <= set(item)
        assert item["danger_class"] in {"Safe", "Euclid", "Keter"}
        assert item["rc_type"]
        assert item["threat_rating"]
        assert len(item["description"]) >= 3
        assert len(item["benefits"]) >= 3
        assert len(item["instructions"]) >= 3
        assert len(item["notes"]) >= 2
        assert set(item["related"]) <= codes
        assert item["code"] not in item["related"]


def test_ghoul_source_and_topics():
    entries = load()
    blob = " ".join(
        " ".join([item["name"], item["category"], item["rc_type"], *item["description"]])
        for item in entries
    ).casefold()
    for topic in ("ukaku", "koukaku", "rinkaku", "bikaku", "kakuja", "quinx", "aogiri"):
        assert topic in blob, topic
    meta = json.loads(GHOUL_FILE.read_text(encoding="utf-8"))["meta"]
    assert "Tokyo Ghoul" in meta["disclaimer"]
    assert "tokyoghoul.fandom.com" in meta["source"]
