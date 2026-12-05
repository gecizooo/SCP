"""A Tanácsok és az Interdimensionális szekció adatainak integritástesztjei."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COUNCIL_FILE = ROOT / "data" / "councils.json"
DIMENSION_FILE = ROOT / "data" / "interdimensional.json"
SCP_FILE = ROOT / "data" / "scps.json"


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_councils_are_five_separate_bodies():
    councils = load(COUNCIL_FILE)["councils"]

    assert len(councils) == 5
    assert [item["code"] for item in councils] == ["O3", "O5", "O7", "O9", "O11"]
    assert len({item["slug"] for item in councils}) == 5
    assert len({item["name"] for item in councils}) == 5
    assert all(item["code"] not in {"003", "005", "007", "009", "011"} for item in councils)


def test_council_required_fields_and_content():
    councils = load(COUNCIL_FILE)["councils"]

    for item in councils:
        assert {
            "code",
            "slug",
            "order",
            "name",
            "domain",
            "mandate",
            "status",
            "founded",
            "clearance",
            "role",
            "description",
            "responsibilities",
            "operations",
            "section_links",
            "quote",
        } <= set(item)
        assert len(item["description"]) >= 2
        assert len(item["responsibilities"]) >= 3
        assert len(item["operations"]) >= 2
        assert item["section_links"]


def test_interdimensional_ids_are_separate():
    main_ids = {item["id"] for item in load(SCP_FILE)["scps"]}
    entries = load(DIMENSION_FILE)["scps"]
    dimension_ids = {item["id"] for item in entries}

    assert len(entries) == 10
    assert [item["id"] for item in entries] == [
        "1001",
        "1002",
        "1003",
        "1004",
        "1005",
        "1006",
        "1007",
        "1008",
        "1009",
        "1010",
    ]
    assert dimension_ids.isdisjoint(main_ids)
    assert len({item["slug"] for item in entries}) == 10


def test_interdimensional_required_fields_and_links():
    entries = load(DIMENSION_FILE)["scps"]
    dimension_ids = {item["id"] for item in entries}

    for item in entries:
        assert {
            "id",
            "slug",
            "order",
            "title",
            "dimension_class",
            "status",
            "quote",
            "description",
            "bullets",
            "related",
        } <= set(item)
        assert item["slug"] == f"scp-{item['id']}"
        assert item["description"]
        assert any("Object Class" in bullet for bullet in item["bullets"])
        assert item["related"]
        assert set(item["related"]) <= dimension_ids


def test_o9_links_to_dimension_section():
    councils = {item["code"]: item for item in load(COUNCIL_FILE)["councils"]}

    assert any(
        link["url"] == "../dimension/index.html"
        for link in councils["O9"]["section_links"]
    )
