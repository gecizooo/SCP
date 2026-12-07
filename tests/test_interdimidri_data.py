"""Az SCP-INTERDIMIDRI szekció adatainak integritástesztjei."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INTERDIMIDRI_FILE = ROOT / "data" / "interdimidri.json"
MAP_FILE = ROOT / "data" / "interdimidri_map.json"
GLYPH_ALPHABET = set("-_>;*<:!?~^=+|/\\")
SAMPLE = "-_-___ >;* >*;"


def load() -> list[dict]:
    return json.loads(INTERDIMIDRI_FILE.read_text(encoding="utf-8"))["interdimidri"]


def load_map() -> dict:
    return json.loads(MAP_FILE.read_text(encoding="utf-8"))


def other_codes() -> set[str]:
    codes = set()
    for filename, key in (
        ("devils.json", "devils"),
        ("pcs.json", "pcs"),
        ("items.json", "items"),
        ("sins.json", "sins"),
        ("shadow.json", "shadow"),
        ("gates.json", "gates"),
        ("anomalies.json", "anomalies"),
        ("interdimensional.json", "scps"),
        ("scps.json", "scps"),
    ):
        for entry in json.loads((ROOT / "data" / filename).read_text(encoding="utf-8"))[key]:
            codes.add(entry.get("code") or entry.get("id"))
    return codes


def test_interdimidri_count_and_identifiers():
    entries = load()
    assert len(entries) == 200
    assert [item["code"] for item in entries] == [
        f"SCP-INTERDIMIDRI-{index:03d}" for index in range(1, 201)
    ]
    assert [item["order"] for item in entries] == list(range(1, 201))
    assert len({item["name"] for item in entries}) == 200
    assert len({item["slug"] for item in entries}) == 200
    assert all(item["slug"] == item["code"].lower() for item in entries)
    assert {item["code"] for item in entries}.isdisjoint(other_codes())


def test_interdimidri_class_distribution():
    entries = load()
    counts = {
        name: sum(item["danger_class"] == name for item in entries)
        for name in ("Safe", "Euclid", "Keter")
    }
    assert counts == {"Safe": 60, "Euclid": 100, "Keter": 40}


def test_interdimidri_glyph_language():
    entries = load()
    utterances = [item["utterance"] for item in entries]
    assert len(set(utterances)) == 200
    assert utterances[0] == SAMPLE
    for item in entries:
        assert item["quote"] == item["utterance"]
        assert item["translation"]
        assert item["alias"]
        assert any(char in GLYPH_ALPHABET for char in item["utterance"])
        assert " " in item["utterance"]


def test_interdimidri_required_fields_and_links():
    entries = load()
    codes = {item["code"] for item in entries}
    for item in entries:
        assert {
            "code", "name", "alias", "category", "effect", "usage", "origin",
            "quote", "utterance", "translation", "danger_class", "status",
            "description", "benefits", "instructions", "notes", "related",
            "order", "slug",
        } <= set(item)
        assert item["danger_class"] in {"Safe", "Euclid", "Keter"}
        assert len(item["description"]) >= 3
        assert len(item["benefits"]) >= 3
        assert len(item["instructions"]) >= 3
        assert len(item["notes"]) >= 2
        assert set(item["related"]) <= codes
        assert item["code"] not in item["related"]


def test_interdimidri_map_data():
    map_data = load_map()
    assert map_data["meta"]["seed"] == 20261206
    assert map_data["meta"]["width"] == 10
    assert map_data["meta"]["height"] == 10
    assert len(map_data["nodes"]) == 100
    assert len(map_data["edges"]) == 180
    node_ids = {node["id"] for node in map_data["nodes"]}
    assert node_ids == {f"SCP-INTERDIMIDRI-{n:03d}" for n in range(101, 201)}
    dossier_utterances = {item["utterance"] for item in load()}
    for node in map_data["nodes"]:
        assert node["glyph"] == node["utterance"]
        assert node["utterance"] in dossier_utterances
        assert node["anomaly"]
        assert node["anomaly_hu"]
        assert 0 <= node["x"] < 10
        assert 0 <= node["y"] < 10
    for edge in map_data["edges"]:
        assert edge["from"] in node_ids
        assert edge["to"] in node_ids
        assert edge["label"]
