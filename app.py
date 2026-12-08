"""SCP Entitásarchívum – FastAPI webalkalmazás.

Indítás:
    python3 -m uvicorn app:app --host 0.0.0.0 --port 9000

A FastAPI a generált statikus oldalakat szolgálja ki, valamint JSON API-t ad
az SCP-, MTF-, SCP-DEVIL-, SCP-PC-, SCP-ITEM-, SCP-GATES-, SCP-ANOMALY-,
SCP-GU-, SCP-GHOUL-, SCP-SINS-, SCP-SHADOW-, Illuminatus Könyvtár-,
Keter feletti szintek-, SCP-7K-, Interdimidri-, tanácsi és interdimenziós
adatokhoz. Az oldalak újragenerálása továbbra is a build.py feladata.
"""

from __future__ import annotations

import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

ROOT = Path(__file__).resolve().parent
SCP_FILE = ROOT / "data" / "scps.json"
MTF_FILE = ROOT / "data" / "mtf.json"
DEVIL_FILE = ROOT / "data" / "devils.json"
PC_FILE = ROOT / "data" / "pcs.json"
ITEM_FILE = ROOT / "data" / "items.json"
GATES_FILE = ROOT / "data" / "gates.json"
ANOMALY_FILE = ROOT / "data" / "anomalies.json"
INTERDIMIDRI_FILE = ROOT / "data" / "interdimidri.json"
GU_FILE = ROOT / "data" / "gu.json"
GHOUL_FILE = ROOT / "data" / "ghouls.json"
SINS_FILE = ROOT / "data" / "sins.json"
SHADOW_FILE = ROOT / "data" / "shadow.json"
LIBRARY_FILE = ROOT / "data" / "illuminatus.json"
LEVELS_FILE = ROOT / "data" / "levels.json"
SIMPLE_FILE = ROOT / "data" / "simple_scps.json"
COUNCIL_FILE = ROOT / "data" / "councils.json"
DIMENSION_FILE = ROOT / "data" / "interdimensional.json"
INDEX_FILE = ROOT / "index.html"
NOT_FOUND_FILE = ROOT / "404.html"

app = FastAPI(
    title="SCP Entitásarchívum – FastAPI",
    version="1.1.0",
    description=(
        "Az SCP Entitásarchívum, az MTF-, az SCP-DEVIL-, az SCP-PC-, az "
        "SCP-ITEM-, az SCP-GATES-, az SCP-ANOMALY-, az SCP-GU-, az "
        "SCP-GHOUL-, az SCP-SINS-, az SCP-SHADOW-, az Illuminatus Könyvtár-, "
        "az Interdimidri-, a Tanácsok és az Interdimensionális szekció FastAPI-s "
        "kiszolgálója. "
        "A HTML-oldalak "
        "mellett JSON API is elérhető."
    ),
)

app.mount("/assets", StaticFiles(directory=ROOT / "assets"), name="assets")


# --------------------------------------------------------------------------- #
# Adatbetöltés
# --------------------------------------------------------------------------- #


@lru_cache(maxsize=4)
def _read_json(path: str, mtime_ns: int) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def scp_data() -> dict[str, Any]:
    return _read_json(str(SCP_FILE), SCP_FILE.stat().st_mtime_ns)


def mtf_data() -> dict[str, Any]:
    return _read_json(str(MTF_FILE), MTF_FILE.stat().st_mtime_ns)


def devil_data() -> dict[str, Any]:
    return _read_json(str(DEVIL_FILE), DEVIL_FILE.stat().st_mtime_ns)


def pc_data() -> dict[str, Any]:
    return _read_json(str(PC_FILE), PC_FILE.stat().st_mtime_ns)


def item_data() -> dict[str, Any]:
    return _read_json(str(ITEM_FILE), ITEM_FILE.stat().st_mtime_ns)


def gates_data() -> dict[str, Any]:
    return _read_json(str(GATES_FILE), GATES_FILE.stat().st_mtime_ns)


def anomaly_data() -> dict[str, Any]:
    return _read_json(str(ANOMALY_FILE), ANOMALY_FILE.stat().st_mtime_ns)


def interdimidri_data() -> dict[str, Any]:
    return _read_json(str(INTERDIMIDRI_FILE), INTERDIMIDRI_FILE.stat().st_mtime_ns)


def gu_data() -> dict[str, Any]:
    return _read_json(str(GU_FILE), GU_FILE.stat().st_mtime_ns)


def ghoul_data() -> dict[str, Any]:
    return _read_json(str(GHOUL_FILE), GHOUL_FILE.stat().st_mtime_ns)


def sins_data() -> dict[str, Any]:
    return _read_json(str(SINS_FILE), SINS_FILE.stat().st_mtime_ns)


def shadow_data() -> dict[str, Any]:
    return _read_json(str(SHADOW_FILE), SHADOW_FILE.stat().st_mtime_ns)


def library_data() -> dict[str, Any]:
    return _read_json(str(LIBRARY_FILE), LIBRARY_FILE.stat().st_mtime_ns)


def levels_data() -> dict[str, Any]:
    return _read_json(str(LEVELS_FILE), LEVELS_FILE.stat().st_mtime_ns)


def simple_data() -> dict[str, Any]:
    return _read_json(str(SIMPLE_FILE), SIMPLE_FILE.stat().st_mtime_ns)


def council_data() -> dict[str, Any]:
    return _read_json(str(COUNCIL_FILE), COUNCIL_FILE.stat().st_mtime_ns)


def dimension_data() -> dict[str, Any]:
    return _read_json(str(DIMENSION_FILE), DIMENSION_FILE.stat().st_mtime_ns)


def scps() -> list[dict[str, Any]]:
    return scp_data()["scps"]


def mtfs() -> list[dict[str, Any]]:
    return mtf_data()["mtfs"]


def devils() -> list[dict[str, Any]]:
    return devil_data()["devils"]


def pcs() -> list[dict[str, Any]]:
    return pc_data()["pcs"]


def items() -> list[dict[str, Any]]:
    return item_data()["items"]


def gates() -> list[dict[str, Any]]:
    return gates_data()["gates"]


def anomalies() -> list[dict[str, Any]]:
    return anomaly_data()["anomalies"]


def interdimidri() -> list[dict[str, Any]]:
    return interdimidri_data()["interdimidri"]


def gus() -> list[dict[str, Any]]:
    return gu_data()["gus"]


def ghouls() -> list[dict[str, Any]]:
    return ghoul_data()["ghouls"]


def sins() -> list[dict[str, Any]]:
    return sins_data()["sins"]


def shadows() -> list[dict[str, Any]]:
    return shadow_data()["shadow"]


def books() -> list[dict[str, Any]]:
    return library_data()["books"]


def levels() -> list[dict[str, Any]]:
    return levels_data()["levels"]


def simple_scps() -> list[dict[str, Any]]:
    return simple_data()["scps"]


def councils() -> list[dict[str, Any]]:
    return council_data()["councils"]


def dimensions() -> list[dict[str, Any]]:
    return dimension_data()["scps"]


def scp_by_id(sid: str) -> dict[str, Any] | None:
    return next((item for item in scps() if item["id"] == sid), None)


def mtf_by_name(value: str) -> dict[str, Any] | None:
    value = value.strip().casefold()
    for item in mtfs():
        if item["code"].casefold() == value or item["slug"].casefold() == value:
            return item
    return None


def devil_by_name(value: str) -> dict[str, Any] | None:
    value = value.strip().casefold()
    if value.isdigit():
        value = f"scp-devil-{int(value):03d}"
    elif value.startswith("devil-"):
        value = f"scp-{value}"
    for item in devils():
        if item["code"].casefold() == value or item["slug"].casefold() == value:
            return item
    return None


def pc_by_name(value: str) -> dict[str, Any] | None:
    value = value.strip().casefold()
    if value.isdigit():
        value = f"scp-pc-{int(value):03d}"
    elif value.startswith("pc-"):
        value = f"scp-{value}"
    for item in pcs():
        if item["code"].casefold() == value or item["slug"].casefold() == value:
            return item
    return None


def item_by_name(value: str) -> dict[str, Any] | None:
    value = value.strip().casefold()
    if value.isdigit():
        value = f"scp-item-{int(value):03d}"
    elif value.startswith("item-"):
        value = f"scp-{value}"
    for item in items():
        if item["code"].casefold() == value or item["slug"].casefold() == value:
            return item
    return None


def gates_by_name(value: str) -> dict[str, Any] | None:
    value = value.strip().casefold()
    if value.isdigit():
        value = f"scp-gates-{int(value):03d}"
    elif value.startswith("gates-"):
        value = f"scp-{value}"
    for item in gates():
        if item["code"].casefold() == value or item["slug"].casefold() == value:
            return item
    return None


def anomaly_by_name(value: str) -> dict[str, Any] | None:
    value = value.strip().casefold()
    if value.isdigit():
        value = f"scp-anomaly-{int(value):03d}"
    elif value.startswith("anomaly-"):
        value = f"scp-{value}"
    for item in anomalies():
        if item["code"].casefold() == value or item["slug"].casefold() == value:
            return item
    return None


def interdimidri_by_name(value: str) -> dict[str, Any] | None:
    value = value.strip().casefold()
    if value.isdigit():
        value = f"scp-interdimidri-{int(value):03d}"
    elif value.startswith("interdimidri-"):
        value = f"scp-{value}"
    for item in interdimidri():
        if item["code"].casefold() == value or item["slug"].casefold() == value:
            return item
    return None


def gu_by_name(value: str) -> dict[str, Any] | None:
    value = value.strip().casefold()
    if value.isdigit():
        value = f"scp-gu-{int(value):03d}"
    elif value.startswith("gu-"):
        value = f"scp-{value}"
    for item in gus():
        if item["code"].casefold() == value or item["slug"].casefold() == value:
            return item
    return None


def ghoul_by_name(value: str) -> dict[str, Any] | None:
    value = value.strip().casefold()
    if value.isdigit():
        value = f"scp-ghoul-{int(value):03d}"
    elif value.startswith("ghoul-"):
        value = f"scp-{value}"
    for item in ghouls():
        if item["code"].casefold() == value or item["slug"].casefold() == value:
            return item
    return None


def sins_by_name(value: str) -> dict[str, Any] | None:
    value = value.strip().casefold()
    if value.isdigit():
        value = f"scp-sins-{int(value):03d}"
    elif value.startswith("sins-"):
        value = f"scp-{value}"
    for item in sins():
        if item["code"].casefold() == value or item["slug"].casefold() == value:
            return item
    return None


def shadow_by_name(value: str) -> dict[str, Any] | None:
    value = value.strip().casefold()
    if value.isdigit():
        value = f"scp-shadow-{int(value):03d}"
    elif value.startswith("shadow-"):
        value = f"scp-{value}"
    for item in shadows():
        if item["code"].casefold() == value or item["slug"].casefold() == value:
            return item
    return None


def council_by_name(value: str) -> dict[str, Any] | None:
    value = value.strip().casefold()
    for item in councils():
        if item["code"].casefold() == value or item["slug"].casefold() == value:
            return item
    return None


def dimension_by_id(value: str) -> dict[str, Any] | None:
    value = value.strip().casefold()
    for item in dimensions():
        if item["id"].casefold() == value or item["slug"].casefold() == value:
            return item
    return None


# --------------------------------------------------------------------------- #
# Segédek
# --------------------------------------------------------------------------- #


def fold(value: Any) -> str:
    normalized = unicodedata.normalize("NFKD", str(value or "").casefold())
    return "".join(char for char in normalized if not unicodedata.combining(char))


def object_class(entry: dict[str, Any]) -> str:
    for bullet in entry.get("bullets", []):
        match = re.search(
            r"Objektumosztály(?:\s*/\s*Object Class)?\s*:\s*"
            r"(Safe|Euclid|Keter|Thaumiel|Apollyon|Archon)",
            str(bullet),
            re.IGNORECASE,
        )
        if match:
            return match.group(1).capitalize()
    return ""


def series(sid: str) -> str:
    return "early" if int(sid) <= 36 else "late"


def scp_blob(entry: dict[str, Any]) -> str:
    return fold(
        " ".join(
            [
                entry["id"],
                entry.get("title", ""),
                entry.get("description", ""),
                *[str(bullet) for bullet in entry.get("bullets", [])],
            ]
        )
    )


def mtf_blob(entry: dict[str, Any]) -> str:
    operations = " ".join(
        f"{operation.get('title', '')} {operation.get('text', '')}"
        for operation in entry.get("operations", [])
    )
    return fold(
        " ".join(
            [
                entry.get("code", ""),
                entry.get("name", ""),
                entry.get("category", ""),
                entry.get("role", ""),
                entry.get("motto", ""),
                *[str(item) for item in entry.get("equipment", [])],
                operations,
            ]
        )
    )


def devil_blob(entry: dict[str, Any]) -> str:
    return fold(
        " ".join(
            [
                entry.get("code", ""),
                entry.get("name", ""),
                entry.get("alias", ""),
                entry.get("concept", ""),
                entry.get("danger_class", ""),
                entry.get("status", ""),
                entry.get("role", ""),
                entry.get("quote", ""),
                *[str(item) for item in entry.get("abilities", [])],
                *[str(item) for item in entry.get("contracts", [])],
            ]
        )
    )


def pc_blob(entry: dict[str, Any]) -> str:
    return fold(
        " ".join(
            [
                entry.get("code", ""),
                entry.get("name", ""),
                entry.get("alias", ""),
                entry.get("concept", ""),
                entry.get("danger_class", ""),
                entry.get("status", ""),
                entry.get("role", ""),
                entry.get("quote", ""),
                *[str(item) for item in entry.get("abilities", [])],
                *[str(line) for line in entry.get("logs", [])],
            ]
        )
    )


def item_blob(entry: dict[str, Any]) -> str:
    return fold(
        " ".join(
            [
                entry.get("code", ""),
                entry.get("name", ""),
                entry.get("alias", ""),
                entry.get("category", ""),
                entry.get("effect", ""),
                entry.get("usage", ""),
                entry.get("origin", ""),
                entry.get("quote", ""),
                entry.get("utterance", ""),
                entry.get("translation", ""),
                entry.get("gu_rank", ""),
                entry.get("gu_path", ""),
                entry.get("gu_chapter", ""),
                entry.get("rc_type", ""),
                entry.get("threat_rating", ""),
                entry.get("danger_class", ""),
                entry.get("status", ""),
                *[str(paragraph) for paragraph in entry.get("description", [])],
                *[str(entry) for entry in entry.get("benefits", [])],
                *[str(entry) for entry in entry.get("instructions", [])],
                *[str(entry) for entry in entry.get("notes", [])],
            ]
        )
    )


def scp_summary(entry: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": entry["id"],
        "title": entry.get("title", ""),
        "series": series(entry["id"]),
        "object_class": object_class(entry),
        "description": entry.get("description", ""),
        "url": f"/scp/scp-{entry['id']}.html",
    }


def mtf_summary(entry: dict[str, Any]) -> dict[str, Any]:
    return {
        "code": entry["code"],
        "name": entry.get("name", ""),
        "category": entry.get("category", ""),
        "category_key": entry.get("category_key", ""),
        "role": entry.get("role", ""),
        "motto": entry.get("motto", ""),
        "url": f"/mtf/{entry['slug']}.html",
    }


def devil_url(entry: dict[str, Any]) -> str:
    if entry.get("order", 0) > 2000:
        return f"/devil-3k/index.html#{entry['slug']}"
    return f"/devil/{entry['slug']}.html"


def devil_summary(entry: dict[str, Any]) -> dict[str, Any]:
    return {
        "code": entry["code"],
        "name": entry.get("name", ""),
        "alias": entry.get("alias", ""),
        "concept": entry.get("concept", ""),
        "danger_class": entry.get("danger_class", ""),
        "status": entry.get("status", ""),
        "role": entry.get("role", ""),
        "url": devil_url(entry),
    }


def pc_summary(entry: dict[str, Any]) -> dict[str, Any]:
    return {
        "code": entry["code"],
        "name": entry.get("name", ""),
        "alias": entry.get("alias", ""),
        "concept": entry.get("concept", ""),
        "danger_class": entry.get("danger_class", ""),
        "status": entry.get("status", ""),
        "role": entry.get("role", ""),
        "url": f"/pc/{entry['slug']}.html",
    }


def item_url(entry: dict[str, Any]) -> str:
    if entry.get("order", 0) > 100:
        return f"/item-10k/index.html#{entry['slug']}"
    return f"/item/{entry['slug']}.html"


def item_summary(entry: dict[str, Any]) -> dict[str, Any]:
    return {
        "code": entry["code"],
        "name": entry.get("name", ""),
        "alias": entry.get("alias", ""),
        "category": entry.get("category", ""),
        "effect": entry.get("effect", ""),
        "danger_class": entry.get("danger_class", ""),
        "status": entry.get("status", ""),
        "url": item_url(entry),
    }


def gates_summary(entry: dict[str, Any]) -> dict[str, Any]:
    return {**item_summary(entry), "url": f"/gates/{entry['slug']}.html"}


def anomaly_summary(entry: dict[str, Any]) -> dict[str, Any]:
    return {**item_summary(entry), "url": f"/anomaly/{entry['slug']}.html"}


def interdimidri_summary(entry: dict[str, Any]) -> dict[str, Any]:
    return {
        **item_summary(entry),
        "utterance": entry.get("utterance", ""),
        "translation": entry.get("translation", ""),
        "url": f"/interdimidri/{entry['slug']}.html",
    }


def gu_summary(entry: dict[str, Any]) -> dict[str, Any]:
    return {
        **item_summary(entry),
        "gu_rank": entry.get("gu_rank", ""),
        "gu_path": entry.get("gu_path", ""),
        "gu_chapter": entry.get("gu_chapter", ""),
        "url": f"/gu/{entry['slug']}.html",
    }


def ghoul_summary(entry: dict[str, Any]) -> dict[str, Any]:
    return {
        **item_summary(entry),
        "rc_type": entry.get("rc_type", ""),
        "threat_rating": entry.get("threat_rating", ""),
        "url": f"/ghoul/{entry['slug']}.html",
    }


def sins_summary(entry: dict[str, Any]) -> dict[str, Any]:
    return {
        **item_summary(entry),
        "url": f"/sins/{entry['slug']}.html",
    }


def shadow_summary(entry: dict[str, Any]) -> dict[str, Any]:
    return {
        **item_summary(entry),
        "url": f"/shadow/{entry['slug']}.html",
    }


def council_blob(entry: dict[str, Any]) -> str:
    operations = " ".join(
        f"{operation.get('title', '')} {operation.get('text', '')}"
        for operation in entry.get("operations", [])
    )
    return fold(
        " ".join(
            [
                entry.get("code", ""),
                entry.get("name", ""),
                entry.get("domain", ""),
                entry.get("mandate", ""),
                entry.get("role", ""),
                entry.get("status", ""),
                entry.get("quote", ""),
                *[str(item) for item in entry.get("responsibilities", [])],
                operations,
            ]
        )
    )


def dimension_blob(entry: dict[str, Any]) -> str:
    return fold(
        " ".join(
            [
                entry.get("id", ""),
                entry.get("title", ""),
                entry.get("dimension_class", ""),
                entry.get("status", ""),
                entry.get("quote", ""),
                entry.get("description", ""),
                *[str(bullet) for bullet in entry.get("bullets", [])],
            ]
        )
    )


def council_summary(entry: dict[str, Any]) -> dict[str, Any]:
    return {
        "code": entry["code"],
        "name": entry.get("name", ""),
        "domain": entry.get("domain", ""),
        "mandate": entry.get("mandate", ""),
        "role": entry.get("role", ""),
        "status": entry.get("status", ""),
        "url": f"/council/{entry['slug']}.html",
    }


def dimension_summary(entry: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": entry["id"],
        "title": entry.get("title", ""),
        "object_class": object_class(entry),
        "dimension_class": entry.get("dimension_class", ""),
        "status": entry.get("status", ""),
        "description": entry.get("description", ""),
        "url": f"/dimension/{entry['slug']}.html",
    }


def html_file(path: Path) -> FileResponse:
    if not path.exists():
        raise HTTPException(status_code=404)
    return FileResponse(
        path,
        media_type="text/html; charset=utf-8",
        headers={"Cache-Control": "no-cache"},
    )


# --------------------------------------------------------------------------- #
# HTML-oldalak
# --------------------------------------------------------------------------- #


@app.get("/", response_class=FileResponse)
def home() -> FileResponse:
    return html_file(INDEX_FILE)


@app.get("/index.html", response_class=FileResponse)
def home_file() -> FileResponse:
    return html_file(INDEX_FILE)


@app.get("/scp/{name}")
def scp_page(name: str):
    if name.endswith(".html"):
        match = re.fullmatch(r"scp-(\d{3,4})\.html", name)
        if not match or scp_by_id(match.group(1)) is None:
            raise HTTPException(status_code=404)
        return html_file(ROOT / "scp" / name)
    if re.fullmatch(r"\d{3,4}", name):
        if scp_by_id(name) is None:
            raise HTTPException(status_code=404)
        return RedirectResponse(f"/scp/scp-{name}.html", status_code=307)
    raise HTTPException(status_code=404)


@app.get("/mtf")
def mtf_index() -> RedirectResponse:
    return RedirectResponse("/mtf/index.html", status_code=307)


@app.get("/mtf/")
def mtf_index_slash() -> RedirectResponse:
    return RedirectResponse("/mtf/index.html", status_code=307)


@app.get("/mtf/{name}")
def mtf_page(name: str):
    if name == "index.html":
        return html_file(ROOT / "mtf" / "index.html")
    if name.endswith(".html"):
        entry = mtf_by_name(name[:-5])
        if entry is None:
            raise HTTPException(status_code=404)
        return html_file(ROOT / "mtf" / f"{entry['slug']}.html")
    entry = mtf_by_name(name)
    if entry is None:
        raise HTTPException(status_code=404)
    return RedirectResponse(f"/mtf/{entry['slug']}.html", status_code=307)


@app.get("/devil")
def devil_index() -> RedirectResponse:
    return RedirectResponse("/devil/index.html", status_code=307)


@app.get("/devil/")
def devil_index_slash() -> RedirectResponse:
    return RedirectResponse("/devil/index.html", status_code=307)


@app.get("/devil/{name}")
def devil_page(name: str):
    if name == "index.html":
        return html_file(ROOT / "devil" / "index.html")
    if name.endswith(".html"):
        entry = devil_by_name(name[:-5])
        if entry is None:
            raise HTTPException(status_code=404)
        if entry["order"] > 2000:
            return RedirectResponse(
                f"/devil-3k/index.html#{entry['slug']}", status_code=307
            )
        return html_file(ROOT / "devil" / f"{entry['slug']}.html")
    entry = devil_by_name(name)
    if entry is None:
        raise HTTPException(status_code=404)
    if entry["order"] > 2000:
        return RedirectResponse(
            f"/devil-3k/index.html#{entry['slug']}", status_code=307
        )
    return RedirectResponse(f"/devil/{entry['slug']}.html", status_code=307)


@app.get("/devil-3k")
def devil3k_index() -> RedirectResponse:
    return RedirectResponse("/devil-3k/index.html", status_code=307)


@app.get("/devil-3k/")
def devil3k_index_slash() -> RedirectResponse:
    return RedirectResponse("/devil-3k/index.html", status_code=307)


@app.get("/devil-3k/index.html")
def devil3k_index_file() -> FileResponse:
    return html_file(ROOT / "devil-3k" / "index.html")


@app.get("/pc")
def pc_index() -> RedirectResponse:
    return RedirectResponse("/pc/index.html", status_code=307)


@app.get("/pc/")
def pc_index_slash() -> RedirectResponse:
    return RedirectResponse("/pc/index.html", status_code=307)


@app.get("/pc/{name}")
def pc_page(name: str):
    if name == "index.html":
        return html_file(ROOT / "pc" / "index.html")
    if name.endswith(".html"):
        entry = pc_by_name(name[:-5])
        if entry is None:
            raise HTTPException(status_code=404)
        return html_file(ROOT / "pc" / f"{entry['slug']}.html")
    entry = pc_by_name(name)
    if entry is None:
        raise HTTPException(status_code=404)
    return RedirectResponse(f"/pc/{entry['slug']}.html", status_code=307)


@app.get("/item")
def item_index() -> RedirectResponse:
    return RedirectResponse("/item/index.html", status_code=307)


@app.get("/item/")
def item_index_slash() -> RedirectResponse:
    return RedirectResponse("/item/index.html", status_code=307)


@app.get("/item/{name}")
def item_page(name: str):
    if name == "index.html":
        return html_file(ROOT / "item" / "index.html")
    if name.endswith(".html"):
        entry = item_by_name(name[:-5])
        if entry is None:
            raise HTTPException(status_code=404)
        if entry["order"] > 100:
            return RedirectResponse(
                f"/item-10k/index.html#{entry['slug']}", status_code=307
            )
        return html_file(ROOT / "item" / f"{entry['slug']}.html")
    entry = item_by_name(name)
    if entry is None:
        raise HTTPException(status_code=404)
    if entry["order"] > 100:
        return RedirectResponse(
            f"/item-10k/index.html#{entry['slug']}", status_code=307
        )
    return RedirectResponse(f"/item/{entry['slug']}.html", status_code=307)


@app.get("/item-10k")
def item10k_index() -> RedirectResponse:
    return RedirectResponse("/item-10k/index.html", status_code=307)


@app.get("/item-10k/")
def item10k_index_slash() -> RedirectResponse:
    return RedirectResponse("/item-10k/index.html", status_code=307)


@app.get("/item-10k/index.html")
def item10k_index_file() -> FileResponse:
    return html_file(ROOT / "item-10k" / "index.html")


@app.get("/gates")
def gates_index() -> RedirectResponse:
    return RedirectResponse("/gates/index.html", status_code=307)


@app.get("/gates/")
def gates_index_slash() -> RedirectResponse:
    return RedirectResponse("/gates/index.html", status_code=307)


@app.get("/gates/{name}")
def gates_page(name: str):
    if name == "index.html":
        return html_file(ROOT / "gates" / "index.html")
    if name.endswith(".html"):
        entry = gates_by_name(name[:-5])
        if entry is None:
            raise HTTPException(status_code=404)
        return html_file(ROOT / "gates" / f"{entry['slug']}.html")
    entry = gates_by_name(name)
    if entry is None:
        raise HTTPException(status_code=404)
    return RedirectResponse(f"/gates/{entry['slug']}.html", status_code=307)


@app.get("/anomaly")
def anomaly_index() -> RedirectResponse:
    return RedirectResponse("/anomaly/index.html", status_code=307)


@app.get("/anomaly/")
def anomaly_index_slash() -> RedirectResponse:
    return RedirectResponse("/anomaly/index.html", status_code=307)


@app.get("/anomaly/{name}")
def anomaly_page(name: str):
    if name == "index.html":
        return html_file(ROOT / "anomaly" / "index.html")
    if name.endswith(".html"):
        entry = anomaly_by_name(name[:-5])
        if entry is None:
            raise HTTPException(status_code=404)
        return html_file(ROOT / "anomaly" / f"{entry['slug']}.html")
    entry = anomaly_by_name(name)
    if entry is None:
        raise HTTPException(status_code=404)
    return RedirectResponse(f"/anomaly/{entry['slug']}.html", status_code=307)


@app.get("/interdimidri")
def interdimidri_index() -> RedirectResponse:
    return RedirectResponse("/interdimidri/index.html", status_code=307)


@app.get("/interdimidri/")
def interdimidri_index_slash() -> RedirectResponse:
    return RedirectResponse("/interdimidri/index.html", status_code=307)


@app.get("/interdimidri/{name}")
def interdimidri_page(name: str):
    if name == "index.html":
        return html_file(ROOT / "interdimidri" / "index.html")
    if name == "map.html":
        return html_file(ROOT / "interdimidri" / "map.html")
    if name.endswith(".html"):
        entry = interdimidri_by_name(name[:-5])
        if entry is None:
            raise HTTPException(status_code=404)
        return html_file(ROOT / "interdimidri" / f"{entry['slug']}.html")
    entry = interdimidri_by_name(name)
    if entry is None:
        raise HTTPException(status_code=404)
    return RedirectResponse(f"/interdimidri/{entry['slug']}.html", status_code=307)


@app.get("/gu")
def gu_index() -> RedirectResponse:
    return RedirectResponse("/gu/index.html", status_code=307)


@app.get("/gu/")
def gu_index_slash() -> RedirectResponse:
    return RedirectResponse("/gu/index.html", status_code=307)


@app.get("/gu/{name}")
def gu_page(name: str):
    if name == "index.html":
        return html_file(ROOT / "gu" / "index.html")
    if name.endswith(".html"):
        entry = gu_by_name(name[:-5])
        if entry is None:
            raise HTTPException(status_code=404)
        return html_file(ROOT / "gu" / f"{entry['slug']}.html")
    entry = gu_by_name(name)
    if entry is None:
        raise HTTPException(status_code=404)
    return RedirectResponse(f"/gu/{entry['slug']}.html", status_code=307)


@app.get("/ghoul")
def ghoul_index() -> RedirectResponse:
    return RedirectResponse("/ghoul/index.html", status_code=307)


@app.get("/ghoul/")
def ghoul_index_slash() -> RedirectResponse:
    return RedirectResponse("/ghoul/index.html", status_code=307)


@app.get("/ghoul/{name}")
def ghoul_page(name: str):
    if name == "index.html":
        return html_file(ROOT / "ghoul" / "index.html")
    if name.endswith(".html"):
        entry = ghoul_by_name(name[:-5])
        if entry is None:
            raise HTTPException(status_code=404)
        return html_file(ROOT / "ghoul" / f"{entry['slug']}.html")
    entry = ghoul_by_name(name)
    if entry is None:
        raise HTTPException(status_code=404)
    return RedirectResponse(f"/ghoul/{entry['slug']}.html", status_code=307)


@app.get("/sins")
def sins_index() -> RedirectResponse:
    return RedirectResponse("/sins/index.html", status_code=307)


@app.get("/sins/")
def sins_index_slash() -> RedirectResponse:
    return RedirectResponse("/sins/index.html", status_code=307)


@app.get("/sins/{name}")
def sins_page(name: str):
    if name == "index.html":
        return html_file(ROOT / "sins" / "index.html")
    if name.endswith(".html"):
        entry = sins_by_name(name[:-5])
        if entry is None:
            raise HTTPException(status_code=404)
        return html_file(ROOT / "sins" / f"{entry['slug']}.html")
    entry = sins_by_name(name)
    if entry is None:
        raise HTTPException(status_code=404)
    return RedirectResponse(f"/sins/{entry['slug']}.html", status_code=307)


@app.get("/shadow")
def shadow_index() -> RedirectResponse:
    return RedirectResponse("/shadow/index.html", status_code=307)


@app.get("/shadow/")
def shadow_index_slash() -> RedirectResponse:
    return RedirectResponse("/shadow/index.html", status_code=307)


@app.get("/shadow/{name}")
def shadow_page(name: str):
    if name == "index.html":
        return html_file(ROOT / "shadow" / "index.html")
    if name.endswith(".html"):
        entry = shadow_by_name(name[:-5])
        if entry is None:
            raise HTTPException(status_code=404)
        return html_file(ROOT / "shadow" / f"{entry['slug']}.html")
    entry = shadow_by_name(name)
    if entry is None:
        raise HTTPException(status_code=404)
    return RedirectResponse(f"/shadow/{entry['slug']}.html", status_code=307)


@app.get("/library")
def library_index() -> RedirectResponse:
    return RedirectResponse("/library/index.html", status_code=307)


@app.get("/library/")
def library_index_slash() -> RedirectResponse:
    return RedirectResponse("/library/index.html", status_code=307)


@app.get("/library/index.html")
def library_index_file() -> FileResponse:
    return html_file(ROOT / "library" / "index.html")


@app.get("/levels")
def levels_index() -> RedirectResponse:
    return RedirectResponse("/levels/index.html", status_code=307)


@app.get("/levels/")
def levels_index_slash() -> RedirectResponse:
    return RedirectResponse("/levels/index.html", status_code=307)


@app.get("/levels/index.html")
def levels_index_file() -> FileResponse:
    return html_file(ROOT / "levels" / "index.html")


@app.get("/scp-7k")
def simple_index() -> RedirectResponse:
    return RedirectResponse("/scp-7k/index.html", status_code=307)


@app.get("/scp-7k/")
def simple_index_slash() -> RedirectResponse:
    return RedirectResponse("/scp-7k/index.html", status_code=307)


@app.get("/scp-7k/index.html")
def simple_index_file() -> FileResponse:
    return html_file(ROOT / "scp-7k" / "index.html")


@app.get("/council")
def council_index() -> RedirectResponse:
    return RedirectResponse("/council/index.html", status_code=307)


@app.get("/council/")
def council_index_slash() -> RedirectResponse:
    return RedirectResponse("/council/index.html", status_code=307)


@app.get("/council/{name}")
def council_page(name: str):
    if name == "index.html":
        return html_file(ROOT / "council" / "index.html")
    if name.endswith(".html"):
        entry = council_by_name(name[:-5])
        if entry is None:
            raise HTTPException(status_code=404)
        return html_file(ROOT / "council" / f"{entry['slug']}.html")
    entry = council_by_name(name)
    if entry is None:
        raise HTTPException(status_code=404)
    return RedirectResponse(f"/council/{entry['slug']}.html", status_code=307)


@app.get("/dimension")
def dimension_index() -> RedirectResponse:
    return RedirectResponse("/dimension/index.html", status_code=307)


@app.get("/dimension/")
def dimension_index_slash() -> RedirectResponse:
    return RedirectResponse("/dimension/index.html", status_code=307)


@app.get("/dimension/{name}")
def dimension_page(name: str):
    if name == "index.html":
        return html_file(ROOT / "dimension" / "index.html")
    match = re.fullmatch(r"(?:scp-)?(\d{3,4})(?:\.html)?", name, re.IGNORECASE)
    if not match:
        raise HTTPException(status_code=404)
    entry = dimension_by_id(match.group(1))
    if entry is None:
        raise HTTPException(status_code=404)
    if name.endswith(".html"):
        return html_file(ROOT / "dimension" / f"{entry['slug']}.html")
    return RedirectResponse(f"/dimension/{entry['slug']}.html", status_code=307)


@app.get("/terkep")
def terkep_index() -> RedirectResponse:
    return RedirectResponse("/terkep/index.html", status_code=307)


@app.get("/terkep/")
def terkep_index_slash() -> RedirectResponse:
    return RedirectResponse("/terkep/index.html", status_code=307)


@app.get("/terkep/index.html")
def terkep_index_file() -> FileResponse:
    return html_file(ROOT / "terkep" / "index.html")


@app.get("/terkep/{name}")
def terkep_asset(name: str) -> FileResponse:
    if name == "map.svg":
        return FileResponse(ROOT / "terkep" / "map.svg", media_type="image/svg+xml")
    if name == "markers.json":
        return FileResponse(
            ROOT / "terkep" / "markers.json", media_type="application/json"
        )
    raise HTTPException(status_code=404)


@app.get("/404.html", response_class=FileResponse)
def not_found_page() -> FileResponse:
    return html_file(NOT_FOUND_FILE)


# --------------------------------------------------------------------------- #
# JSON API
# --------------------------------------------------------------------------- #


@app.get("/api/health")
def api_health() -> dict[str, Any]:
    return {
        "status": "ok",
        "scps": len(scps()),
        "mtf": len(mtfs()),
        "devil": len(devils()),
        "pc": len(pcs()),
        "item": len(items()),
        "gates": len(gates()),
        "anomaly": len(anomalies()),
        "interdimidri": len(interdimidri()),
        "gu": len(gus()),
        "ghoul": len(ghouls()),
        "sins": len(sins()),
        "shadow": len(shadows()),
        "library": len(books()),
        "levels": len(levels()),
        "simple_scps": len(simple_scps()),
        "total_scps": len(scps()) + len(simple_scps()),
        "council": len(councils()),
        "dimension": len(dimensions()),
        "scp_updated": scp_data().get("meta", {}).get("updated", ""),
        "mtf_updated": mtf_data().get("meta", {}).get("updated", ""),
        "devil_updated": devil_data().get("meta", {}).get("updated", ""),
        "pc_updated": pc_data().get("meta", {}).get("updated", ""),
        "item_updated": item_data().get("meta", {}).get("updated", ""),
        "gates_updated": gates_data().get("meta", {}).get("updated", ""),
        "anomaly_updated": anomaly_data().get("meta", {}).get("updated", ""),
        "interdimidri_updated": interdimidri_data().get("meta", {}).get("updated", ""),
        "gu_updated": gu_data().get("meta", {}).get("updated", ""),
        "ghoul_updated": ghoul_data().get("meta", {}).get("updated", ""),
        "sins_updated": sins_data().get("meta", {}).get("updated", ""),
        "shadow_updated": shadow_data().get("meta", {}).get("updated", ""),
        "library_updated": library_data().get("meta", {}).get("updated", ""),
        "levels_updated": levels_data().get("meta", {}).get("updated", ""),
        "simple_updated": simple_data().get("meta", {}).get("updated", ""),
        "council_updated": council_data().get("meta", {}).get("updated", ""),
        "dimension_updated": dimension_data().get("meta", {}).get("updated", ""),
    }


@app.get("/api/scps")
def api_scps(
    q: str | None = None,
    series_filter: Literal["early", "late"] | None = Query(
        default=None, alias="series"
    ),
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    query = fold(q or "")
    items = [
        entry
        for entry in scps()
        if (not series_filter or series(entry["id"]) == series_filter)
        and (not query or query in scp_blob(entry))
    ]
    items.sort(key=lambda entry: int(entry["id"]))
    total = len(items)
    page = items[offset : offset + limit]
    return {
        "total": total,
        "count": len(page),
        "offset": offset,
        "limit": limit,
        "items": [scp_summary(entry) for entry in page],
    }


@app.get("/api/scps/{scp_id}")
def api_scp(scp_id: str) -> dict[str, Any]:
    match = re.fullmatch(r"(?:scp-)?(\d{3,4})", scp_id.strip(), re.IGNORECASE)
    if not match:
        raise HTTPException(status_code=404)
    entry = scp_by_id(match.group(1))
    if entry is None:
        raise HTTPException(status_code=404)
    return {
        **entry,
        "series": series(entry["id"]),
        "object_class": object_class(entry),
        "url": f"/scp/scp-{entry['id']}.html",
    }


@app.get("/api/mtf")
def api_mtf(
    q: str | None = None,
    category: str | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    query = fold(q or "")
    category_key = (category or "").strip()
    items = [
        entry
        for entry in mtfs()
        if (not category_key or entry.get("category_key") == category_key)
        and (not query or query in mtf_blob(entry))
    ]
    items.sort(key=lambda entry: entry.get("order", 0))
    total = len(items)
    page = items[offset : offset + limit]
    return {
        "total": total,
        "count": len(page),
        "offset": offset,
        "limit": limit,
        "categories": mtf_data().get("categories", []),
        "items": [mtf_summary(entry) for entry in page],
    }


@app.get("/api/mtf/{code}")
def api_mtf_detail(code: str) -> dict[str, Any]:
    entry = mtf_by_name(code)
    if entry is None:
        raise HTTPException(status_code=404)
    return {**entry, "url": f"/mtf/{entry['slug']}.html"}


@app.get("/api/devil")
def api_devil(
    q: str | None = None,
    class_filter: str | None = Query(default=None, alias="class"),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    query = fold(q or "")
    danger_class = (class_filter or "").strip().casefold()
    items = [
        entry
        for entry in devils()
        if (
            not danger_class
            or entry.get("danger_class", "").casefold() == danger_class
        )
        and (not query or query in devil_blob(entry))
    ]
    items.sort(key=lambda entry: entry.get("order", 0))
    total = len(items)
    page = items[offset : offset + limit]
    return {
        "total": total,
        "count": len(page),
        "offset": offset,
        "limit": limit,
        "items": [devil_summary(entry) for entry in page],
    }


@app.get("/api/devil/{code}")
def api_devil_detail(code: str) -> dict[str, Any]:
    entry = devil_by_name(code)
    if entry is None:
        raise HTTPException(status_code=404)
    return {**entry, "url": devil_url(entry)}


@app.get("/api/pc")
def api_pc(
    q: str | None = None,
    class_filter: str | None = Query(default=None, alias="class"),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    query = fold(q or "")
    danger_class = (class_filter or "").strip().casefold()
    items = [
        entry
        for entry in pcs()
        if (
            not danger_class
            or entry.get("danger_class", "").casefold() == danger_class
        )
        and (not query or query in pc_blob(entry))
    ]
    items.sort(key=lambda entry: entry.get("order", 0))
    total = len(items)
    page = items[offset : offset + limit]
    return {
        "total": total,
        "count": len(page),
        "offset": offset,
        "limit": limit,
        "items": [pc_summary(entry) for entry in page],
    }


@app.get("/api/pc/{code}")
def api_pc_detail(code: str) -> dict[str, Any]:
    entry = pc_by_name(code)
    if entry is None:
        raise HTTPException(status_code=404)
    return {**entry, "url": f"/pc/{entry['slug']}.html"}


@app.get("/api/item")
def api_item(
    q: str | None = None,
    class_filter: str | None = Query(default=None, alias="class"),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    query = fold(q or "")
    danger_class = (class_filter or "").strip().casefold()
    items_list = [
        entry
        for entry in items()
        if (
            not danger_class
            or entry.get("danger_class", "").casefold() == danger_class
        )
        and (not query or query in item_blob(entry))
    ]
    items_list.sort(key=lambda entry: entry.get("order", 0))
    total = len(items_list)
    page = items_list[offset : offset + limit]
    return {
        "total": total,
        "count": len(page),
        "offset": offset,
        "limit": limit,
        "items": [item_summary(entry) for entry in page],
    }


@app.get("/api/item/{code}")
def api_item_detail(code: str) -> dict[str, Any]:
    entry = item_by_name(code)
    if entry is None:
        raise HTTPException(status_code=404)
    return {**entry, "url": item_url(entry)}


@app.get("/api/gates")
def api_gates(
    q: str | None = None,
    class_filter: str | None = Query(default=None, alias="class"),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    query = fold(q or "")
    danger_class = (class_filter or "").strip().casefold()
    entries = [
        entry
        for entry in gates()
        if (
            not danger_class
            or entry.get("danger_class", "").casefold() == danger_class
        )
        and (not query or query in item_blob(entry))
    ]
    entries.sort(key=lambda entry: entry.get("order", 0))
    total = len(entries)
    page = entries[offset : offset + limit]
    return {
        "total": total,
        "count": len(page),
        "offset": offset,
        "limit": limit,
        "items": [gates_summary(entry) for entry in page],
    }


@app.get("/api/gates/{code}")
def api_gates_detail(code: str) -> dict[str, Any]:
    entry = gates_by_name(code)
    if entry is None:
        raise HTTPException(status_code=404)
    return {**entry, "url": f"/gates/{entry['slug']}.html"}


@app.get("/api/anomaly")
def api_anomaly(
    q: str | None = None,
    class_filter: str | None = Query(default=None, alias="class"),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    query = fold(q or "")
    danger_class = (class_filter or "").strip().casefold()
    entries = [
        entry
        for entry in anomalies()
        if (
            not danger_class
            or entry.get("danger_class", "").casefold() == danger_class
        )
        and (not query or query in item_blob(entry))
    ]
    entries.sort(key=lambda entry: entry.get("order", 0))
    total = len(entries)
    page = entries[offset : offset + limit]
    return {
        "total": total,
        "count": len(page),
        "offset": offset,
        "limit": limit,
        "items": [anomaly_summary(entry) for entry in page],
    }


@app.get("/api/anomaly/{code}")
def api_anomaly_detail(code: str) -> dict[str, Any]:
    entry = anomaly_by_name(code)
    if entry is None:
        raise HTTPException(status_code=404)
    return {**entry, "url": f"/anomaly/{entry['slug']}.html"}


@app.get("/api/interdimidri")
def api_interdimidri(
    q: str | None = None,
    class_filter: str | None = Query(default=None, alias="class"),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    query = fold(q or "")
    danger_class = (class_filter or "").strip().casefold()
    entries = [
        entry
        for entry in interdimidri()
        if (
            not danger_class
            or entry.get("danger_class", "").casefold() == danger_class
        )
        and (not query or query in item_blob(entry))
    ]
    entries.sort(key=lambda entry: entry.get("order", 0))
    total = len(entries)
    page = entries[offset : offset + limit]
    return {
        "total": total,
        "count": len(page),
        "offset": offset,
        "limit": limit,
        "items": [interdimidri_summary(entry) for entry in page],
    }


@app.get("/api/interdimidri/{code}")
def api_interdimidri_detail(code: str) -> dict[str, Any]:
    entry = interdimidri_by_name(code)
    if entry is None:
        raise HTTPException(status_code=404)
    return {**entry, "url": f"/interdimidri/{entry['slug']}.html"}


@app.get("/api/gu")
def api_gu(
    q: str | None = None,
    class_filter: str | None = Query(default=None, alias="class"),
    limit: int = Query(default=50, ge=1, le=300),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    query = fold(q or "")
    danger_class = (class_filter or "").strip().casefold()
    entries = [
        entry
        for entry in gus()
        if (
            not danger_class
            or entry.get("danger_class", "").casefold() == danger_class
        )
        and (not query or query in item_blob(entry))
    ]
    entries.sort(key=lambda entry: entry.get("order", 0))
    total = len(entries)
    page = entries[offset : offset + limit]
    return {
        "total": total,
        "count": len(page),
        "offset": offset,
        "limit": limit,
        "items": [gu_summary(entry) for entry in page],
    }


@app.get("/api/gu/{code}")
def api_gu_detail(code: str) -> dict[str, Any]:
    entry = gu_by_name(code)
    if entry is None:
        raise HTTPException(status_code=404)
    return {**entry, "url": f"/gu/{entry['slug']}.html"}


@app.get("/api/ghoul")
def api_ghoul(
    q: str | None = None,
    class_filter: str | None = Query(default=None, alias="class"),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    query = fold(q or "")
    danger_class = (class_filter or "").strip().casefold()
    entries = [
        entry
        for entry in ghouls()
        if (
            not danger_class
            or entry.get("danger_class", "").casefold() == danger_class
        )
        and (not query or query in item_blob(entry))
    ]
    entries.sort(key=lambda entry: entry.get("order", 0))
    total = len(entries)
    page = entries[offset : offset + limit]
    return {
        "total": total,
        "count": len(page),
        "offset": offset,
        "limit": limit,
        "items": [ghoul_summary(entry) for entry in page],
    }


@app.get("/api/ghoul/{code}")
def api_ghoul_detail(code: str) -> dict[str, Any]:
    entry = ghoul_by_name(code)
    if entry is None:
        raise HTTPException(status_code=404)
    return {**entry, "url": f"/ghoul/{entry['slug']}.html"}


@app.get("/api/sins")
def api_sins(
    q: str | None = None,
    class_filter: str | None = Query(default=None, alias="class"),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    query = fold(q or "")
    danger_class = (class_filter or "").strip().casefold()
    entries = [
        entry
        for entry in sins()
        if (
            not danger_class
            or entry.get("danger_class", "").casefold() == danger_class
        )
        and (not query or query in item_blob(entry))
    ]
    entries.sort(key=lambda entry: entry.get("order", 0))
    total = len(entries)
    page = entries[offset : offset + limit]
    return {
        "total": total,
        "count": len(page),
        "offset": offset,
        "limit": limit,
        "items": [sins_summary(entry) for entry in page],
    }


@app.get("/api/sins/{code}")
def api_sins_detail(code: str) -> dict[str, Any]:
    entry = sins_by_name(code)
    if entry is None:
        raise HTTPException(status_code=404)
    return {**entry, "url": f"/sins/{entry['slug']}.html"}


@app.get("/api/shadow")
def api_shadow(
    q: str | None = None,
    class_filter: str | None = Query(default=None, alias="class"),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    query = fold(q or "")
    danger_class = (class_filter or "").strip().casefold()
    entries = [
        entry
        for entry in shadows()
        if (
            not danger_class
            or entry.get("danger_class", "").casefold() == danger_class
        )
        and (not query or query in item_blob(entry))
    ]
    entries.sort(key=lambda entry: entry.get("order", 0))
    total = len(entries)
    page = entries[offset : offset + limit]
    return {
        "total": total,
        "count": len(page),
        "offset": offset,
        "limit": limit,
        "items": [shadow_summary(entry) for entry in page],
    }


@app.get("/api/shadow/{code}")
def api_shadow_detail(code: str) -> dict[str, Any]:
    entry = shadow_by_name(code)
    if entry is None:
        raise HTTPException(status_code=404)
    return {**entry, "url": f"/shadow/{entry['slug']}.html"}


@app.get("/api/library")
def api_library(
    q: str | None = None,
    category: str | None = None,
    limit: int = Query(default=50, ge=1, le=2000),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    query = fold(q or "")
    category_key = (category or "").strip().casefold()
    entries = [
        book
        for book in books()
        if (not category_key or book.get("category_key") == category_key)
        and (
            not query
            or query in fold(
                " ".join(
                    [
                        book.get("catalog", ""), book.get("title", ""),
                        book.get("author", ""), str(book.get("year", "")),
                        book.get("category", ""), book.get("rarity", ""),
                        book.get("status", ""), book.get("shelf", ""),
                        book.get("blurb", ""),
                    ]
                )
            )
        )
    ]
    entries.sort(key=lambda book: book.get("order", 0))
    total = len(entries)
    page = entries[offset : offset + limit]
    return {
        "total": total,
        "count": len(page),
        "offset": offset,
        "limit": limit,
        "items": page,
    }


@app.get("/api/library/{catalog}")
def api_library_detail(catalog: str) -> dict[str, Any]:
    value = catalog.strip().casefold()
    if value.isdigit():
        value = f"ill-{int(value):04d}"
    for book in books():
        if book["catalog"].casefold() == value:
            return book
    raise HTTPException(status_code=404)


@app.get("/api/levels")
def api_levels() -> dict[str, Any]:
    items = levels()
    return {"total": len(items), "count": len(items), "items": items}


@app.get("/api/levels/{name}")
def api_levels_detail(name: str) -> dict[str, Any]:
    value = name.strip().casefold()
    for level in levels():
        if level["code"].casefold() == value or level["name"].casefold() == value:
            return level
    raise HTTPException(status_code=404)


@app.get("/api/simple-scps")
def api_simple_scps(
    q: str | None = None,
    class_filter: str | None = Query(default=None, alias="class"),
    limit: int = Query(default=50, ge=1, le=5000),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    query = fold(q or "")
    object_class = (class_filter or "").strip().casefold()
    entries = [
        entry
        for entry in simple_scps()
        if (
            not object_class
            or entry.get("object_class", "").casefold() == object_class
        )
        and (
            not query
            or query in fold(
                " ".join(
                    [
                        entry.get("id", ""), entry.get("title", ""),
                        entry.get("object_class", ""), entry.get("category", ""),
                        entry.get("summary", ""), entry.get("containment", ""),
                        entry.get("status", ""),
                    ]
                )
            )
        )
    ]
    entries.sort(key=lambda entry: entry.get("order", 0))
    total = len(entries)
    page = entries[offset : offset + limit]
    return {
        "total": total,
        "count": len(page),
        "offset": offset,
        "limit": limit,
        "items": page,
    }


@app.get("/api/simple-scps/{scp_id}")
def api_simple_scp_detail(scp_id: str) -> dict[str, Any]:
    value = scp_id.strip().casefold().removeprefix("scp-")
    for entry in simple_scps():
        if entry["id"] == value:
            return entry
    raise HTTPException(status_code=404)


@app.get("/api/council")
def api_council(
    q: str | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    query = fold(q or "")
    items = [
        entry
        for entry in councils()
        if not query or query in council_blob(entry)
    ]
    items.sort(key=lambda entry: entry.get("order", 0))
    total = len(items)
    page = items[offset : offset + limit]
    return {
        "total": total,
        "count": len(page),
        "offset": offset,
        "limit": limit,
        "items": [council_summary(entry) for entry in page],
    }


@app.get("/api/council/{code}")
def api_council_detail(code: str) -> dict[str, Any]:
    entry = council_by_name(code)
    if entry is None:
        raise HTTPException(status_code=404)
    return {**entry, "url": f"/council/{entry['slug']}.html"}


@app.get("/api/dimension")
def api_dimension(
    q: str | None = None,
    class_filter: str | None = Query(default=None, alias="class"),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    query = fold(q or "")
    danger_class = (class_filter or "").strip().casefold()
    items = [
        entry
        for entry in dimensions()
        if (
            not danger_class
            or object_class(entry).casefold() == danger_class
        )
        and (not query or query in dimension_blob(entry))
    ]
    items.sort(key=lambda entry: entry.get("order", 0))
    total = len(items)
    page = items[offset : offset + limit]
    return {
        "total": total,
        "count": len(page),
        "offset": offset,
        "limit": limit,
        "items": [dimension_summary(entry) for entry in page],
    }


@app.get("/api/dimension/{dimension_id}")
def api_dimension_detail(dimension_id: str) -> dict[str, Any]:
    match = re.fullmatch(
        r"(?:scp-)?(\d{3,4})(?:\.html)?", dimension_id.strip(), re.IGNORECASE
    )
    if not match:
        raise HTTPException(status_code=404)
    entry = dimension_by_id(match.group(1))
    if entry is None:
        raise HTTPException(status_code=404)
    return {
        **entry,
        "object_class": object_class(entry),
        "url": f"/dimension/{entry['slug']}.html",
    }


# --------------------------------------------------------------------------- #
# Hibaoldal
# --------------------------------------------------------------------------- #


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    request: Request, exc: StarletteHTTPException
) -> HTMLResponse | JSONResponse:
    if exc.status_code == 404:
        if request.url.path.startswith("/api/"):
            return JSONResponse({"detail": "Not found"}, status_code=404)
        content = NOT_FOUND_FILE.read_text(encoding="utf-8")
        return HTMLResponse(content, status_code=404)
    return JSONResponse({"detail": exc.detail}, status_code=exc.status_code)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="0.0.0.0", port=9000, reload=False)
