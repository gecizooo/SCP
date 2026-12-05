"""Az admin adatkezelő magjának egységtesztjei (Kivy nélkül)."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest

import admin_model as model


def sample_site() -> dict:
    return {
        "meta": {
            "title": "Teszt archívum",
            "subtitle": "Teszt felirat",
            "updated": "2020-01-01",
        },
        "scps": [
            {
                "id": "001",
                "title": "Első entitás",
                "description": "Az SCP-002-re hivatkozik.",
                "bullets": ["Első pont.", "Második pont."],
            },
            {
                "id": "002",
                "title": "Második entitás",
                "description": "",
                "bullets": ["Visszahivatkozik az SCP-001-re."],
            },
        ],
    }


def write_site(path: Path, site: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(site, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def test_load_and_normalize(tmp_path: Path):
    path = tmp_path / "scps.json"
    write_site(path, sample_site())

    site = model.load_site(path)

    assert site["meta"]["title"] == "Teszt archívum"
    assert [entry["id"] for entry in site["scps"]] == ["001", "002"]
    assert site["scps"][0]["bullets"] == ["Első pont.", "Második pont."]


def test_load_rejects_invalid_id(tmp_path: Path):
    path = tmp_path / "scps.json"
    site = sample_site()
    site["scps"][0]["id"] = "1"
    write_site(path, site)

    with pytest.raises(model.SiteError, match="Három- vagy négyjegyű"):
        model.load_site(path)


def test_load_rejects_duplicate_id(tmp_path: Path):
    path = tmp_path / "scps.json"
    site = sample_site()
    site["scps"][1]["id"] = "001"
    write_site(path, site)

    with pytest.raises(model.SiteError, match="többször"):
        model.load_site(path)


def test_load_rejects_invalid_json(tmp_path: Path):
    path = tmp_path / "scps.json"
    path.write_text("{nem json", encoding="utf-8")

    with pytest.raises(model.SiteError, match="Érvénytelen JSON"):
        model.load_site(path)


def test_next_id():
    assert model.next_id([]) == "001"
    assert model.next_id([{"id": "001"}, {"id": "089"}]) == "090"

    assert model.next_id([{"id": "999"}]) == "1000"
    assert model.next_id([{"id": "1000"}]) == "1001"

    with pytest.raises(model.SiteError, match="foglalt"):
        model.next_id([{"id": "9999"}])


def test_template_entry():
    entry = model.make_template_entry(
        [{"id": "001"}], sid="042"
    )

    assert entry["id"] == "042"
    assert "SCP-042" in entry["description"]
    assert len(entry["bullets"]) == 6
    assert any("SCP-042" in bullet for bullet in entry["bullets"])
    assert any("Object Class" in bullet for bullet in entry["bullets"])
    assert any("Related documents" in bullet for bullet in entry["bullets"])
    assert entry["title"] == "Új entitás"


def test_apply_template_preserves_title_and_id():
    entry = {"id": "007", "title": "Őrzött cím", "description": "", "bullets": []}
    result = model.apply_template(entry)

    assert result["id"] == "007"
    assert result["title"] == "Őrzött cím"
    assert "SCP-007" in result["description"]


def test_validate_entry_reports_duplicate():
    site = sample_site()
    candidate = {"id": "001", "title": "Új", "description": "", "bullets": []}

    errors = model.validate_entry(candidate, site["scps"])

    assert any("már létezik" in error for error in errors)


def test_validate_entry_allows_own_index():
    site = sample_site()

    errors = model.validate_entry(site["scps"][0], site["scps"], index=0)

    assert errors == []


def test_save_creates_backup_and_updates_meta(tmp_path: Path):
    path = tmp_path / "scps.json"
    write_site(path, sample_site())
    site = model.load_site(path)
    site["scps"][0]["title"] = "Módosított entitás"

    saved = model.save_site(site, path)

    assert path.exists()
    assert model.backup_path(path).exists()
    assert saved["meta"]["updated"] == date.today().isoformat()
    backup = json.loads(model.backup_path(path).read_text(encoding="utf-8"))
    assert backup["scps"][0]["title"] == "Első entitás"
    assert model.load_site(path)["scps"][0]["title"] == "Módosított entitás"


def test_stats_and_excerpt():
    site = sample_site()
    first = site["scps"][0]
    stats = model.entry_stats(first)

    assert stats["bullets"] == 2
    assert stats["references"] == 1
    assert model.excerpt(first).startswith("Az SCP-002-re hivatkozik.")


def test_fold_search_is_accent_insensitive():
    assert model.fold("Őrzött Entitás") == model.fold("orzott entitas")
    assert "entitas" in model.search_blob(sample_site()["scps"][1])


def test_validate_site():
    assert model.validate_site(sample_site()) == []

    broken = sample_site()
    broken["scps"][0]["id"] = "abc"
    assert model.validate_site(broken)
