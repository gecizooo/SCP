"""Az SCP Entitásarchívum admin felületének adatkezelő magja.

A modul független a Kivytól, így önállóan tesztelhető. Kezeli a
``data/scps.json`` betöltését, validálását, mentését, az új azonosítók
kiosztását, valamint a statikus oldalak újragenerálását.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from copy import deepcopy
from datetime import date
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "scps.json"
BUILD_SCRIPT = ROOT / "build.py"

ID_RE = re.compile(r"^\d{3,4}$")
SCP_REF_RE = re.compile(r"SCP-(\d{3,4})\b")

DEFAULT_META: dict[str, str] = {
    "title": "SCP Entitásarchívum",
    "subtitle": "Entitásdokumentumok egyetlen, teljesen összelinkelt archívumban.",
    "updated": "",
}

#: Új dokumentumhoz beszúrható, szabványos SCP-cikkvázlat.
TEMPLATE_DESCRIPTION = (
    "Az SCP-{id} egy [entitástípus], amelyet a [helyszín] körzetében "
    "figyeltek meg. A dokumentum a [megfigyelési időszak] alatt rögzített "
    "adatok alapján készült."
)
TEMPLATE_BULLETS = (
    "Objektumosztály / Object Class: [Safe/Euclid/Keter]",
    "Tárolási eljárás / Special Containment Procedures — HU: Az SCP-{id}-et "
    "a [helyszín] elkülönített egységében kell tartani; a hozzáférés "
    "[engedélyszint] engedélyhez kötött. | EN: SCP-{id} is to be kept in a "
    "secure containment unit at [site]; access requires [clearance] clearance.",
    "Leírás / Description (EN): SCP-{id} is an anomalous entity associated "
    "with [theme]. The documentation records its observed behaviour.",
    "Viselkedés / Behavior — HU: [A működés, a hatás és az ismétlődő "
    "mintázatok leírása.] | EN: [Description of its behaviour, effects, and "
    "recurring patterns.]",
    "Megjegyzés / Notes — HU: [Kiegészítő megfigyelés, kutatási adat vagy "
    "nyitott kérdés.] | EN: [Additional observation, research data, or open "
    "question.]",
    "Kapcsolódó dokumentumok / Related documents: SCP-001, SCP-002",
)


class SiteError(ValueError):
    """Hibás, nem olvasható vagy nem menthető archívumadat."""


# --------------------------------------------------------------------------- #
# Normalizálás és betöltés
# --------------------------------------------------------------------------- #


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _clean_bullets(value: Any, *, context: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list):
        raise SiteError(f"{context}: a felsorolások mezőnek listának kell lennie.")
    bullets: list[str] = []
    for item in value:
        text = _clean_text(item)
        if text:
            bullets.append(text)
    return bullets


def normalize_site(raw: Any) -> dict[str, Any]:
    """A JSON-ból betöltött adat ellenőrzése és egységesítése."""
    if not isinstance(raw, dict):
        raise SiteError("A JSON gyökere objektum legyen.")

    raw_meta = raw.get("meta") or {}
    if not isinstance(raw_meta, dict):
        raise SiteError("A meta mezőnek objektumnak kell lennie.")
    meta = {str(key): _clean_text(value) for key, value in raw_meta.items()}
    meta = {**DEFAULT_META, **meta}

    raw_scps = raw.get("scps")
    if not isinstance(raw_scps, list):
        raise SiteError("Az scps mezőnek listának kell lennie.")

    scps: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, item in enumerate(raw_scps, start=1):
        if not isinstance(item, dict):
            raise SiteError(f"A(z) {index}. bejegyzés nem objektum.")
        sid = _clean_text(item.get("id"))
        if not ID_RE.fullmatch(sid):
            raise SiteError(
                f"A(z) {index}. bejegyzés azonosítója érvénytelen: {sid!r}. "
                "Három- vagy négyjegyű számot kell használni (pl. 042 vagy 1000)."
            )
        if sid in seen:
            raise SiteError(f"Az SCP-{sid} azonosító többször szerepel.")
        seen.add(sid)

        title = _clean_text(item.get("title"))
        if not title:
            raise SiteError(f"Az SCP-{sid} bejegyzésnek nincs címe.")

        entry = deepcopy(item)
        entry["id"] = sid
        entry["title"] = title
        entry["description"] = _clean_text(item.get("description"))
        entry["bullets"] = _clean_bullets(
            item.get("bullets"), context=f"SCP-{sid}"
        )
        scps.append(entry)

    return {"meta": meta, "scps": scps}


def load_site(path: str | Path = DATA_FILE) -> dict[str, Any]:
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise SiteError(f"Nem található az adatfájl: {path}") from exc
    except OSError as exc:
        raise SiteError(f"Az adatfájl olvasása nem sikerült: {exc}") from exc

    try:
        raw = json.loads(text)
    except json.JSONDecodeError as exc:
        raise SiteError(
            f"Érvénytelen JSON a(z) {path.name} fájlban "
            f"({exc.lineno}. sor, {exc.colno}. oszlop): {exc.msg}"
        ) from exc
    return normalize_site(raw)


# --------------------------------------------------------------------------- #
# Mentés
# --------------------------------------------------------------------------- #


def backup_path(path: str | Path = DATA_FILE) -> Path:
    path = Path(path)
    return path.with_name(f"{path.stem}.backup{path.suffix}")


def save_site(
    site: dict[str, Any],
    path: str | Path = DATA_FILE,
    *,
    backup: bool = True,
) -> dict[str, Any]:
    """Validált, atomikus mentés; mentés előtt biztonsági másolat készül."""
    normalized = normalize_site(site)
    normalized["meta"]["updated"] = date.today().isoformat()
    path = Path(path)

    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        if backup and path.exists():
            shutil.copy2(path, backup_path(path))

        payload = json.dumps(normalized, ensure_ascii=False, indent=2) + "\n"
        temp = path.with_name(f".{path.name}.tmp")
        try:
            temp.write_text(payload, encoding="utf-8")
            os.replace(temp, path)
        finally:
            if temp.exists():
                temp.unlink()
    except OSError as exc:
        raise SiteError(f"A mentés nem sikerült: {exc}") from exc

    return normalized


# --------------------------------------------------------------------------- #
# Azonosítók, sablon és statisztikák
# --------------------------------------------------------------------------- #


def next_id(scps: list[dict[str, Any]]) -> str:
    numbers = [
        int(entry["id"])
        for entry in scps
        if ID_RE.fullmatch(_clean_text(entry.get("id")))
    ]
    candidate = max(numbers, default=0) + 1
    if candidate > 9999:
        raise SiteError("Minden elérhető azonosító foglalt (SCP-001–SCP-9999).")
    return f"{candidate:03d}"


def apply_template(entry: dict[str, Any]) -> dict[str, Any]:
    """Az SCP-cikkvázlat beillesztése a bejegyzés leírásába és felsorolásaiba."""
    result = deepcopy(entry)
    sid = _clean_text(result.get("id")) or "XXX"
    result["description"] = TEMPLATE_DESCRIPTION.format(id=sid)
    result["bullets"] = [line.format(id=sid) for line in TEMPLATE_BULLETS]
    return result


def make_template_entry(
    scps: list[dict[str, Any]], sid: str | None = None
) -> dict[str, Any]:
    entry = {
        "id": sid or next_id(scps),
        "title": "Új entitás",
        "description": "",
        "bullets": [],
    }
    return apply_template(entry)


def entry_text(entry: dict[str, Any]) -> str:
    bullets = entry.get("bullets") or []
    parts = [_clean_text(entry.get("description"))]
    if isinstance(bullets, list):
        parts.extend(_clean_text(bullet) for bullet in bullets)
    return " ".join(part for part in parts if part).strip()


def excerpt(entry: dict[str, Any], limit: int = 220) -> str:
    text = re.sub(r"\s+", " ", entry_text(entry)).strip()
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


def entry_stats(entry: dict[str, Any]) -> dict[str, int]:
    text = entry_text(entry)
    bullets = entry.get("bullets") or []
    return {
        "bullets": len(bullets) if isinstance(bullets, list) else 0,
        "characters": len(text),
        "references": len(set(SCP_REF_RE.findall(text))),
    }


def series_key(sid: str) -> str:
    try:
        number = int(sid)
    except (TypeError, ValueError):
        return "unknown"
    return "early" if number <= 36 else "late"


def series_label(sid: str) -> str:
    return {
        "early": "Első sorozat",
        "late": "Második sorozat",
    }.get(series_key(sid), "Ismeretlen sorozat")


def fold(text: str) -> str:
    """Kis- és nagybetűtől, valamint ékezetektől független kereséshez."""
    decomposed = unicodedata.normalize("NFKD", _clean_text(text).casefold())
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def search_blob(entry: dict[str, Any]) -> str:
    return fold(f"SCP-{entry.get('id', '')} {entry.get('title', '')} "
                f"{entry_text(entry)}")


# --------------------------------------------------------------------------- #
# Validálás
# --------------------------------------------------------------------------- #


def validate_entry(
    entry: dict[str, Any],
    scps: list[dict[str, Any]],
    *,
    index: int | None = None,
) -> list[str]:
    errors: list[str] = []
    sid = _clean_text(entry.get("id"))

    if not ID_RE.fullmatch(sid):
        errors.append("Az azonosító három- vagy négyjegyű szám legyen (pl. 042 vagy 1000).")
    if not _clean_text(entry.get("title")):
        errors.append("A cím nem lehet üres.")

    if sid and ID_RE.fullmatch(sid):
        for other_index, other in enumerate(scps):
            if index is not None and other_index == index:
                continue
            if _clean_text(other.get("id")) == sid:
                errors.append(f"Az SCP-{sid} azonosító már létezik.")
                break

    return errors


def validate_site(site: dict[str, Any]) -> list[str]:
    try:
        normalize_site(site)
    except SiteError as exc:
        return [str(exc)]
    return []


# --------------------------------------------------------------------------- #
# Generálás
# --------------------------------------------------------------------------- #


def run_build(root: str | Path = ROOT) -> tuple[bool, str]:
    """A build.py futtatása; (siker, kimenet vagy hibaüzenet) párral tér vissza."""
    root = Path(root)
    script = root / "build.py"
    if not script.exists():
        return False, f"Nem található a generátor: {script}"

    try:
        completed = subprocess.run(
            [sys.executable, str(script)],
            cwd=str(root),
            capture_output=True,
            text=True,
            timeout=120,
        )
    except subprocess.TimeoutExpired:
        return False, "A generálás 120 másodperc alatt nem fejeződött be."
    except OSError as exc:
        return False, f"A generátor indítása nem sikerült: {exc}"

    output = (completed.stdout or "").strip()
    error = (completed.stderr or "").strip()
    if completed.returncode != 0:
        details = "\n".join(part for part in (output, error) if part)
        return False, details or (
            f"A generátor hibakóddal lépett ki: {completed.returncode}"
        )
    return True, output or "Az oldalak elkészültek."
