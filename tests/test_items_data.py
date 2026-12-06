"""Az SCP-ITEM szekció adatainak integritástesztjei."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ITEM_FILE = ROOT / "data" / "items.json"
DEVIL_FILE = ROOT / "data" / "devils.json"
PC_FILE = ROOT / "data" / "pcs.json"
SCP_FILE = ROOT / "data" / "scps.json"


def load_items() -> list[dict]:
    return json.loads(ITEM_FILE.read_text(encoding="utf-8"))["items"]


def test_item_count_and_identifiers_are_separate():
    items = load_items()
    devils = json.loads(DEVIL_FILE.read_text(encoding="utf-8"))["devils"]
    pcs = json.loads(PC_FILE.read_text(encoding="utf-8"))["pcs"]
    scps = json.loads(SCP_FILE.read_text(encoding="utf-8"))["scps"]

    assert len(items) == 10000
    assert [item["code"] for item in items] == [
        f"SCP-ITEM-{index:03d}" for index in range(1, 10001)
    ]
    assert [item["order"] for item in items] == list(range(1, 10001))
    assert len({item["name"] for item in items}) == 10000
    assert len({item["slug"] for item in items}) == 10000
    assert all(item["code"].startswith("SCP-ITEM-") for item in items)
    assert all(item["slug"] == item["code"].lower() for item in items)
    assert {item["code"] for item in items}.isdisjoint(
        {item["code"] for item in devils}
    )
    assert {item["code"] for item in items}.isdisjoint(
        {item["code"] for item in pcs}
    )
    assert {item["code"] for item in items}.isdisjoint(
        {item["id"] for item in scps}
    )


def test_item_required_fields_and_content():
    items = load_items()
    codes = {item["code"] for item in items}
    classes = {"Safe", "Euclid", "Keter"}

    for item in items:
        assert {
            "code",
            "name",
            "alias",
            "category",
            "effect",
            "usage",
            "origin",
            "quote",
            "danger_class",
            "status",
            "description",
            "benefits",
            "instructions",
            "notes",
            "related",
            "order",
            "slug",
        } <= set(item)
        assert item["danger_class"] in classes
        assert item["category"]
        assert item["effect"]
        assert item["usage"]
        assert item["origin"]
        assert item["quote"]
        assert len(item["description"]) >= 3
        assert len(item["benefits"]) >= 3
        assert len(item["instructions"]) >= 3
        assert len(item["notes"]) >= 2
        assert item["related"]
        assert set(item["related"]) <= codes
        assert item["code"] not in item["related"]


def test_item_class_distribution_and_positive_tone():
    items = load_items()
    counts = {
        name: sum(item["danger_class"] == name for item in items)
        for name in ("Safe", "Euclid", "Keter")
    }
    assert counts == {"Safe": 5000, "Euclid": 3500, "Keter": 1500}

    blob = " ".join(
        " ".join(
            [
                item["effect"],
                item["usage"],
                *item["description"],
            ]
        )
        for item in items
    ).casefold()
    for forbidden in ("horror", "gyilkos", "vér", "halál", "kín", "fenyeget"):
        assert forbidden not in blob, forbidden
    assert "segít" in blob or "jótékony" in blob or "barátságos" in blob
