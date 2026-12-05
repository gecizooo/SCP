"""Az SCP-PC szekció adatainak integritástesztjei."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PC_FILE = ROOT / "data" / "pcs.json"
DEVIL_FILE = ROOT / "data" / "devils.json"
SCP_FILE = ROOT / "data" / "scps.json"


def load_pcs() -> list[dict]:
    return json.loads(PC_FILE.read_text(encoding="utf-8"))["pcs"]


def test_pc_count_and_identifiers_are_separate():
    pcs = load_pcs()
    devils = json.loads(DEVIL_FILE.read_text(encoding="utf-8"))["devils"]
    scps = json.loads(SCP_FILE.read_text(encoding="utf-8"))["scps"]

    assert len(pcs) == 100
    assert [item["code"] for item in pcs] == [
        f"SCP-PC-{index:03d}" for index in range(1, 101)
    ]
    assert [item["order"] for item in pcs] == list(range(1, 101))
    assert len({item["name"] for item in pcs}) == 100
    assert len({item["slug"] for item in pcs}) == 100
    assert all(item["code"].startswith("SCP-PC-") for item in pcs)
    assert all(item["slug"] == item["code"].lower() for item in pcs)
    assert {item["code"] for item in pcs}.isdisjoint(
        {item["code"] for item in devils}
    )
    assert {item["code"] for item in pcs}.isdisjoint(
        {item["id"] for item in scps}
    )


def test_pc_required_fields_and_content():
    pcs = load_pcs()
    codes = {item["code"] for item in pcs}
    classes = {"Safe", "Euclid", "Keter"}

    for item in pcs:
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
            "logs",
            "related",
            "order",
            "slug",
        } <= set(item)
        assert item["danger_class"] in classes
        assert len(item["description"]) >= 3
        assert len(item["abilities"]) >= 3
        assert len(item["logs"]) >= 2
        assert item["related"]
        assert set(item["related"]) <= codes
        assert item["code"] not in item["related"]


def test_pc_class_distribution():
    pcs = load_pcs()
    counts = {
        name: sum(item["danger_class"] == name for item in pcs)
        for name in ("Safe", "Euclid", "Keter")
    }
    assert counts == {"Safe": 25, "Euclid": 45, "Keter": 30}


def test_pc_virus_and_it_topics_present():
    pcs = load_pcs()
    blob = " ".join(
        " ".join(
            [
                item["name"],
                item["concept"],
                item["role"],
                *item["description"],
                *item["abilities"],
                *item["logs"],
            ]
        )
        for item in pcs
    ).casefold()
    for topic in ("vírus", "féreg", "trójai", "rootkit", "bootkit", "firmware", "cache", "dll", "folyamat"):
        assert topic in blob, topic
