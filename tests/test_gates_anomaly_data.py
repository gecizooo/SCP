"""Az SCP-GATES és SCP-ANOMALY szekciók adatainak integritástesztjei."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GATES_FILE = ROOT / "data" / "gates.json"
ANOMALY_FILE = ROOT / "data" / "anomalies.json"


def load(path: Path, key: str) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))[key]


def other_codes() -> set[str]:
    codes = set()
    for filename, key in (
        ("devils.json", "devils"),
        ("pcs.json", "pcs"),
        ("items.json", "items"),
        ("sins.json", "sins"),
        ("shadow.json", "shadow"),
        ("interdimensional.json", "scps"),
        ("scps.json", "scps"),
    ):
        for entry in json.loads((ROOT / "data" / filename).read_text(encoding="utf-8"))[key]:
            codes.add(entry.get("code") or entry.get("id"))
    return codes


def check_section(path: Path, key: str, prefix: str, counts: dict[str, int]) -> None:
    entries = load(path, key)
    codes = {item["code"] for item in entries}
    assert len(entries) == 100
    assert [item["code"] for item in entries] == [
        f"{prefix}-{index:03d}" for index in range(1, 101)
    ]
    assert [item["order"] for item in entries] == list(range(1, 101))
    assert len({item["name"] for item in entries}) == 100
    assert len({item["slug"] for item in entries}) == 100
    assert all(item["slug"] == item["code"].lower() for item in entries)
    assert codes.isdisjoint(other_codes())
    assert {
        name: sum(item["danger_class"] == name for item in entries)
        for name in ("Safe", "Euclid", "Keter")
    } == counts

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


def test_gates_data():
    check_section(
        GATES_FILE,
        "gates",
        "SCP-GATES",
        {"Safe": 40, "Euclid": 40, "Keter": 20},
    )


def test_anomaly_data():
    check_section(
        ANOMALY_FILE,
        "anomalies",
        "SCP-ANOMALY",
        {"Safe": 30, "Euclid": 50, "Keter": 20},
    )
