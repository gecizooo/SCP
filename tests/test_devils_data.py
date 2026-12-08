"""Az SCP-DEVIL szekció adatainak integritástesztjei."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEVIL_FILE = ROOT / "data" / "devils.json"


def load_devils() -> list[dict]:
    return json.loads(DEVIL_FILE.read_text(encoding="utf-8"))["devils"]


def test_devil_count_and_identifiers_are_separate():
    devils = load_devils()

    assert len(devils) == 5000
    assert [item["code"] for item in devils] == [
        f"SCP-DEVIL-{index:03d}" for index in range(1, 5001)
    ]
    assert len({item["name"] for item in devils}) == 5000
    assert len({item["slug"] for item in devils}) == 5000
    assert all(item["code"].startswith("SCP-DEVIL-") for item in devils)


def test_devil_class_distribution():
    devils = load_devils()
    counts = {
        name: sum(item["danger_class"] == name for item in devils)
        for name in ("Safe", "Euclid", "Keter")
    }
    assert counts == {"Safe": 1451, "Euclid": 2057, "Keter": 1492}


def test_devil_required_fields_and_content():
    devils = load_devils()
    codes = {item["code"] for item in devils}
    classes = {"Safe", "Euclid", "Keter"}

    for item in devils:
        assert {
            "code",
            "name",
            "alias",
            "concept",
            "danger_class",
            "status",
            "role",
            "quote",
            "description",
            "abilities",
            "containment",
            "contracts",
            "related",
            "order",
            "slug",
        } <= set(item)
        assert item["slug"] == item["code"].lower()
        assert item["danger_class"] in classes
        assert len(item["description"]) >= 3
        assert len(item["abilities"]) >= 3
        assert len(item["contracts"]) >= 2
        assert item["related"]
        assert set(item["related"]) <= codes
        assert item["code"] not in item["related"]
