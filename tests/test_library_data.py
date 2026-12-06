"""Az Illuminatus Könyvtár adatainak integritástesztjei."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIBRARY_FILE = ROOT / "data" / "illuminatus.json"


def load() -> list[dict]:
    return json.loads(LIBRARY_FILE.read_text(encoding="utf-8"))["books"]


def test_library_count_and_uniqueness():
    books = load()
    assert len(books) == 1472
    assert len({book["title"] for book in books}) == 1472
    assert len({book["author"] for book in books}) == 1472
    assert len({book["catalog"] for book in books}) == 1472
    assert [book["order"] for book in books] == list(range(1, 1473))


def test_library_required_fields():
    books = load()
    categories = set()
    for book in books:
        assert {
            "catalog", "title", "author", "year", "category", "category_key",
            "rarity", "rarity_key", "status", "status_key", "shelf", "blurb",
            "order",
        } <= set(book)
        categories.add(book["category"])
        assert book["catalog"].startswith("ILL-")
        assert 1472 <= book["year"] <= 2026
        assert book["title"]
        assert book["author"]
        assert book["shelf"]
        assert book["blurb"]
    assert len(categories) == 10


def test_library_meta_is_fictional():
    meta = json.loads(LIBRARY_FILE.read_text(encoding="utf-8"))["meta"]
    assert "1472" in meta["subtitle"]
    assert "Fiktív" in meta["disclaimer"]
