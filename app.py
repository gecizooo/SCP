"""SCP Entitásarchívum – FastAPI webalkalmazás.

Indítás:
    python3 -m uvicorn app:app --host 0.0.0.0 --port 9000

A FastAPI a generált statikus oldalakat szolgálja ki, valamint JSON API-t ad
az SCP- és MTF-adatokhoz. Az oldalak újragenerálása továbbra is a build.py
feladata.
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
INDEX_FILE = ROOT / "index.html"
NOT_FOUND_FILE = ROOT / "404.html"

app = FastAPI(
    title="SCP Entitásarchívum – FastAPI",
    version="1.0.0",
    description=(
        "Az SCP Entitásarchívum és az MTF-archívum FastAPI-s kiszolgálója. "
        "A HTML-oldalak mellett JSON API is elérhető."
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


def scps() -> list[dict[str, Any]]:
    return scp_data()["scps"]


def mtfs() -> list[dict[str, Any]]:
    return mtf_data()["mtfs"]


def scp_by_id(sid: str) -> dict[str, Any] | None:
    return next((item for item in scps() if item["id"] == sid), None)


def mtf_by_name(value: str) -> dict[str, Any] | None:
    value = value.strip().casefold()
    for item in mtfs():
        if item["code"].casefold() == value or item["slug"].casefold() == value:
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
        "scp_updated": scp_data().get("meta", {}).get("updated", ""),
        "mtf_updated": mtf_data().get("meta", {}).get("updated", ""),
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
