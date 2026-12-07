"""Az SCP-SINS szekció adatainak integritástesztjei."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SINS_FILE = ROOT / "data" / "sins.json"


def load() -> list[dict]:
    return json.loads(SINS_FILE.read_text(encoding="utf-8"))["sins"]


def test_sins_count_and_identifiers():
    entries = load()
    assert len(entries) == 100
    assert [item["code"] for item in entries] == [
        f"SCP-SINS-{index:03d}" for index in range(1, 101)
    ]
    assert [item["order"] for item in entries] == list(range(1, 101))
    assert len({item["name"] for item in entries}) == 100
    assert len({item["slug"] for item in entries}) == 100
    assert all(item["slug"] == item["code"].lower() for item in entries)


def test_sins_class_and_category_distribution():
    entries = load()
    counts = {
        name: sum(item["danger_class"] == name for item in entries)
        for name in ("Safe", "Euclid", "Keter")
    }
    assert counts == {"Safe": 17, "Euclid": 40, "Keter": 43}

    categories = {
        name: sum(item["category"] == name for item in entries)
        for name in {
            "Főbűn", "Parancsolat", "Arkangyal", "Szent Lovag",
            "Szent Kincs", "Démoni képesség", "Istennői képesség",
            "Tündér képesség", "Óriás képesség", "Tiltott mágia",
            "Isteni erő", "Kombinált technika",
        }
    }
    assert categories == {
        "Főbűn": 7, "Parancsolat": 10, "Arkangyal": 4, "Szent Lovag": 8,
        "Szent Kincs": 10, "Démoni képesség": 10, "Istennői képesség": 10,
        "Tündér képesség": 8, "Óriás képesség": 6, "Tiltott mágia": 10,
        "Isteni erő": 7, "Kombinált technika": 10,
    }


def test_sins_required_fields_and_links():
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


def test_sins_source_and_topics():
    entries = load()
    blob = " ".join(
        " ".join([item["name"], item["effect"], *item["description"]])
        for item in entries
    ).casefold()
    for topic in (
        "meliodas", "full counter", "hellblaze", "ark", "disaster",
        "ten commandments", "sunshine", "dark matter",
    ):
        assert topic in blob, topic
    meta = json.loads(SINS_FILE.read_text(encoding="utf-8"))["meta"]
    assert "The Seven Deadly Sins" in meta["disclaimer"]
    assert "Nanatsu no Taizai" in meta["source"]
