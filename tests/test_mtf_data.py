"""Az MTF-adatfájl integritástesztjei."""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "mtf.json"


def load_data() -> dict:
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def test_mtf_counts_and_categories():
    data = load_data()
    mtfs = data["mtfs"]
    categories = data["categories"]

    assert len(mtfs) == 100
    assert len(categories) == 20
    counts = Counter(item["category_key"] for item in mtfs)
    assert set(counts) == {category["key"] for category in categories}
    assert all(count == 5 for count in counts.values())


def test_mtf_codes_and_names_are_unique():
    mtfs = load_data()["mtfs"]

    assert len({item["code"] for item in mtfs}) == len(mtfs)
    assert len({item["slug"] for item in mtfs}) == len(mtfs)
    assert len({item["name"] for item in mtfs}) == len(mtfs)


def test_mtf_required_fields():
    mtfs = load_data()["mtfs"]

    for item in mtfs:
        assert re.fullmatch(r"[A-Z][a-z]+-\d+", item["code"])
        assert item["name"].strip()
        assert item["category"].strip()
        assert item["role"].strip()
        assert item["motto"].strip()
        assert len(item["description"]) >= 3
        assert all(paragraph.strip() for paragraph in item["description"])
        assert len(item["equipment"]) >= 4
        assert len(item["operations"]) >= 2
        assert item["founded"].isdigit()
        assert item["strength"].endswith("fő")
        assert item["losses"].endswith("fő")
        assert item["status"].strip()


def test_mtf_category_keys_are_known():
    data = load_data()
    keys = {category["key"] for category in data["categories"]}
    assert all(item["category_key"] in keys for item in data["mtfs"])
