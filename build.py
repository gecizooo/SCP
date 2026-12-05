#!/usr/bin/env python3
"""
SCP Entitásarchívum – statikus oldalgenerátor.

Használat:
    python3 build.py

A tartalom a data/scps.json fájlban van. A generátor minden bejegyzéshez
külön HTML-oldalt készít, és a szövegben előforduló SCP-azonosítókat
automatikusan a megfelelő oldalra linkeli.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "scps.json"
SITE = json.loads(DATA_FILE.read_text(encoding="utf-8"))
SCPS = SITE["scps"]
BY_ID = {item["id"]: item for item in SCPS}
IDS = [item["id"] for item in SCPS]
TOTAL = len(SCPS)

MTF_FILE = ROOT / "data" / "mtf.json"
MTF_SITE = json.loads(MTF_FILE.read_text(encoding="utf-8"))
MTFS = MTF_SITE["mtfs"]
MTF_CATEGORIES = MTF_SITE["categories"]
MTF_BY_CODE = {item["code"]: item for item in MTFS}
MTF_TOTAL = len(MTFS)
MTF_CATEGORY_LABELS = {
    category["key"]: category["label"] for category in MTF_CATEGORIES
}
MTF_CATEGORY_SHORT = {
    category["key"]: category["label"].split(",")[0].strip().upper()
    for category in MTF_CATEGORIES
}

SCP_PATTERN = re.compile(r"SCP-(\d{3,4})\b")

SERIES = {
    "early": {"label": "Első sorozat", "upper": "ELSŐ SOROZAT"},
    "late": {"label": "Második sorozat", "upper": "MÁSODIK SOROZAT"},
}


def series_key(sid: str) -> str:
    return "early" if int(sid) <= 36 else "late"


for _series_key, _series in SERIES.items():
    _series_ids = [sid for sid in IDS if series_key(sid) == _series_key]
    _series["range"] = (
        f"{_series_ids[0]}–{_series_ids[-1]}" if _series_ids else "–"
    )


def body_text(item: dict) -> str:
    return " ".join([item.get("description", ""), *item.get("bullets", [])]).strip()


CLASS_PATTERN = re.compile(
    r"Objektumosztály(?:\s*/\s*Object Class)?\s*:\s*"
    r"(Safe|Euclid|Keter|Thaumiel|Apollyon|Archon)",
    re.IGNORECASE,
)


def item_class(item: dict) -> str:
    """A felsorolásokból kiolvasott objektumosztály (ha van)."""
    for bullet in item.get("bullets", []):
        match = CLASS_PATTERN.search(str(bullet))
        if match:
            return match.group(1).capitalize()
    return ""


def render_bullet(bullet: str, prefix: str) -> str:
    """A szerkezeti címkék félkövér kiemelése a felsorolásokban."""
    text = str(bullet)
    match = re.match(r"^([^:—]{2,90}?)(\s*[:—]\s*)(.+)$", text, re.S)
    if match:
        label = match.group(1).strip().lower()
        known = (
            " / " in label
            or label.startswith(
                (
                    "neve",
                    "objektumosztály",
                    "tárolási",
                    "leírás",
                    "viselkedés",
                    "megjegyzés",
                )
            )
        )
        if known:
            return (
                f"<li><strong>{esc(match.group(1))}</strong>"
                f"{esc(match.group(2))}{linkify(match.group(3), prefix)}</li>"
            )
    return f"<li>{linkify(text, prefix)}</li>"


def render_body(item: dict, prefix: str) -> str:
    chunks: list[str] = []

    if item.get("description"):
        chunks.append(
            f'<p class="doc-lead">{linkify(item["description"], prefix)}</p>'
        )

    if item.get("bullets"):
        bullets = "".join(
            render_bullet(bullet, prefix) for bullet in item["bullets"]
        )
        chunks.append(f'<ul class="doc-list">{bullets}</ul>')

    return "\n".join(chunks)


def collect_links() -> tuple[dict[str, list[str]], dict[str, list[str]], int]:
    """Kimenő és bejövő hivatkozások, valamint az egyedi linkek száma."""
    outgoing: dict[str, list[str]] = {}
    incoming: dict[str, list[str]] = {sid: [] for sid in IDS}

    for item in SCPS:
        found = {
            ref
            for ref in SCP_PATTERN.findall(body_text(item))
            if ref in BY_ID and ref != item["id"]
        }
        outgoing[item["id"]] = sorted(found)
        for ref in found:
            incoming[ref].append(item["id"])

    for sid in incoming:
        incoming[sid].sort()

    total_links = sum(len(refs) for refs in outgoing.values())
    return outgoing, incoming, total_links


OUTGOING, INCOMING, TOTAL_LINKS = collect_links()


def esc(value: str) -> str:
    return html.escape(value)


def linkify(text: str, prefix: str) -> str:
    """Az SCP-XXX előfordulásokat belső linkké alakítja, minden mást escape-el."""
    result: list[str] = []
    last = 0

    for match in SCP_PATTERN.finditer(text):
        result.append(esc(text[last : match.start()]))
        sid = match.group(1)
        if sid in BY_ID:
            result.append(
                f'<a class="scp-ref" href="{prefix}scp/scp-{sid}.html">SCP-{sid}</a>'
            )
        else:
            result.append(esc(match.group(0)))
        last = match.end()

    result.append(esc(text[last:]))
    return "".join(result)


def ref_list(ref_ids: list[str], prefix: str, empty_text: str) -> str:
    if not ref_ids:
        return f'<p class="side-empty">{esc(empty_text)}</p>'

    rows = []
    for ref in ref_ids:
        target = BY_ID[ref]
        rows.append(
            f'<li><a class="ref-link" href="{prefix}scp/scp-{ref}.html">'
            f'<span class="ref-link__id">SCP-{ref}</span>'
            f'<span class="ref-link__title">{esc(target["title"])}</span>'
            f'<span class="ref-link__arrow" aria-hidden="true">→</span>'
            f"</a></li>"
        )
    return f'<ul class="ref-list">{"".join(rows)}</ul>'


def header(
    prefix: str, active_id: str | None = None, active_nav: str | None = None
) -> str:
    current = ""
    if active_id:
        current = (
            f'<a class="nav-id" href="{prefix}scp/scp-{active_id}.html" '
            f'aria-current="page">SCP-{active_id}</a>'
        )

    archive_current = ' aria-current="page"' if active_nav == "index" else ""
    mtf_current = ' aria-current="page"' if active_nav == "mtf" else ""

    return f"""
<header class="site-header">
  <div class="wrap site-header__inner">
    <a class="brand" href="{prefix}index.html" aria-label="SCP Entitásarchívum – főoldal">
      <span class="brand__mark" aria-hidden="true"><span></span></span>
      <span class="brand__text"><strong>SCP</strong><small>ENTITÁS-ARCHÍVUM</small></span>
    </a>
    <nav class="site-nav" aria-label="Fő navigáció">
      <a class="site-nav__link" href="{prefix}index.html"{archive_current}>Archívum</a>
      <a class="site-nav__link" href="{prefix}index.html#jegyzek">Jegyzék</a>
      <a class="site-nav__link" href="{prefix}mtf/index.html"{mtf_current}>MTF</a>
      {current}
      <span class="system-status"><span class="system-status__dot" aria-hidden="true"></span>ONLINE</span>
    </nav>
  </div>
</header>"""


def footer(prefix: str) -> str:
    return f"""
<footer class="site-footer">
  <div class="wrap site-footer__inner">
    <div class="site-footer__brand">
      <span class="site-footer__sigil" aria-hidden="true">SCP</span>
      <div>
        <strong>Entitásarchívum</strong>
        <span>{TOTAL} dokumentum · {MTF_TOTAL} MTF · teljesen összelinkelve</span>
      </div>
    </div>
    <p class="site-footer__note">Rajongói archívum. Nem hivatalos SCP Foundation-kiadvány.</p>
    <div class="site-footer__links">
      <a href="{prefix}index.html">Archívum</a>
      <a href="{prefix}mtf/index.html">MTF</a>
      <a href="#top">Oldal tetejére ↑</a>
    </div>
  </div>
</footer>"""


def shell(
    *,
    title: str,
    description: str,
    prefix: str,
    body: str,
    active_id: str | None = None,
    page_class: str = "",
    active_nav: str | None = None,
    extra_scripts: tuple[str, ...] = (),
) -> str:
    reading = (
        '<div class="reading-progress" aria-hidden="true">'
        '<span class="reading-progress__bar" data-reading-progress></span></div>'
        if active_id
        else ""
    )
    nav = (
        active_nav
        if active_nav is not None
        else ("index" if page_class == "page-index" else None)
    )
    scripts = "".join(
        f'<script src="{prefix}assets/{name}" defer></script>'
        for name in extra_scripts
    )

    return f"""<!doctype html>
<html lang="hu">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="dark">
  <meta name="theme-color" content="#08090b">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:type" content="website">
  <link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{prefix}assets/styles.css">
</head>
<body id="top" class="{page_class}">
  <a class="skip-link" href="#tartalom">Ugrás a tartalomhoz</a>
  {reading}
  {header(prefix, active_id, nav)}
  {body}
  {footer(prefix)}
  <script src="{prefix}assets/app.js" defer></script>
  {scripts}
</body>
</html>
"""


def card(item: dict, index: int) -> str:
    sid = item["id"]
    key = series_key(sid)
    series = SERIES[key]
    obj_class = item_class(item)
    excerpt = body_text(item)
    search_blob = f"SCP-{sid} {item['title']} {excerpt}"
    series_text = series["upper"]
    if obj_class:
        series_text += f" · {obj_class.upper()}"

    return f"""
      <a class="card" href="scp/scp-{sid}.html" data-card data-id="{sid}" data-series="{key}" data-search="{esc(search_blob)}" aria-label="SCP-{sid} – {esc(item['title'])} dokumentum megnyitása" style="--i:{index % 12}">
        <span class="card__top">
          <span class="card__id">SCP-{sid}</span>
          <span class="card__series">{series_text}</span>
        </span>
        <h3 class="card__title">{esc(item['title'])}</h3>
        <span class="card__excerpt">{esc(excerpt)}</span>
        <span class="card__cta">Dokumentum megnyitása <span class="card__arrow" aria-hidden="true">→</span></span>
      </a>"""


def build_index() -> str:
    cards = "".join(card(item, idx) for idx, item in enumerate(SCPS))
    early_count = sum(1 for sid in IDS if series_key(sid) == "early")
    late_count = TOTAL - early_count
    series_count = sum(
        1 for key in SERIES if any(series_key(sid) == key for sid in IDS)
    )

    body = f"""
<main id="tartalom">
  <section class="hero">
    <div class="wrap hero__inner">
      <p class="kicker"><span class="kicker__line" aria-hidden="true"></span>BELSŐ ARCHÍVUM<span class="kicker__sep">/</span>SCP-{IDS[0]} — SCP-{IDS[-1]}</p>
      <h1 class="hero__title">Minden entitás.<br> <span>Egy archívum.</span></h1>
      <p class="hero__lead">{esc(SITE['meta']['subtitle'])} Minden SCP-azonosító saját dokumentumoldalra vezet, a szövegen belüli kereszthivatkozások pedig automatikusan követhetők.</p>
      <div class="hero__actions">
        <a class="button button--primary" href="#jegyzek">Jegyzék megnyitása <span aria-hidden="true">↓</span></a>
        <a class="button button--ghost" href="scp/scp-001.html">SCP-001 megnyitása <span aria-hidden="true">→</span></a>
        <a class="button button--ghost" href="mtf/index.html">MTF-egységek <span aria-hidden="true">→</span></a>
      </div>
      <dl class="stats">
        <div class="stats__item"><dt>Dokumentum</dt><dd>{TOTAL:02d}</dd></div>
        <div class="stats__item"><dt>Sorozat</dt><dd>{series_count:02d}</dd></div>
        <div class="stats__item"><dt>Kereszthivatkozás</dt><dd>{TOTAL_LINKS:02d}</dd></div>
        <div class="stats__item"><dt>Önálló oldal</dt><dd>{TOTAL:02d}</dd></div>
      </dl>
    </div>
  </section>

  <div class="wrap">
    <div class="feature-strip" aria-label="Az archívum jellemzői">
      <div class="feature">
        <span class="feature__num">01</span>
        <div><strong>Minden azonosító külön oldal</strong><span>Az archívum mind a {TOTAL} bejegyzése saját dokumentummal rendelkezik.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">02</span>
        <div><strong>Linkelt kereszthivatkozások</strong><span>A dokumentumokban szereplő SCP-hivatkozások a megfelelő oldalra mutatnak.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">03</span>
        <div><strong>Kereshető teljes szöveg</strong><span>Keresés azonosítóra, címre és a dokumentumok teljes szövegére.</span></div>
      </div>
    </div>
  </div>

  <section class="archive wrap" id="jegyzek" aria-labelledby="jegyzek-cim">
    <div class="section-head">
      <div>
        <p class="eyebrow">01 / JEGYZÉK</p>
        <h2 id="jegyzek-cim">Az összes entitás</h2>
      </div>
      <p class="section-head__note">Válassz egy azonosítót, vagy szűrj sorozat és szöveg alapján. A kártyák teljes felülete kattintható. Az MTF-egységek külön szekcióban érhetők el: <a class="meta-link" href="mtf/index.html">MTF-archívum →</a></p>
    </div>

    <div class="toolbar">
      <div class="searchbox">
        <svg class="searchbox__icon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"></circle><path d="m16 16 4.2 4.2"></path></svg>
        <label class="sr-only" for="scp-search">Keresés az archívumban</label>
        <input id="scp-search" type="search" placeholder="Keresés azonosítóra, címre vagy szövegre…" autocomplete="off" spellcheck="false" data-search>
        <kbd class="searchbox__key" aria-hidden="true">/</kbd>
      </div>
      <div class="chips" role="group" aria-label="Szűrés sorozat szerint">
        <button class="chip is-active" type="button" data-filter="all" aria-pressed="true">Mind <span>{TOTAL}</span></button>
        <button class="chip" type="button" data-filter="early" aria-pressed="false">{SERIES['early']['range']} <span>{early_count}</span></button>
        <button class="chip" type="button" data-filter="late" aria-pressed="false">{SERIES['late']['range']} <span>{late_count}</span></button>
      </div>
    </div>

    <div class="results-line">
      <p aria-live="polite"><strong data-result-count>{TOTAL}</strong> bejegyzés megjelenítve</p>
      <button class="text-button" type="button" data-reset hidden>Szűrők törlése</button>
    </div>

    <div class="card-grid" data-card-grid>
      {cards}
    </div>

    <div class="empty-state" data-empty hidden>
      <span class="empty-state__code" aria-hidden="true">0 / {TOTAL:03d}</span>
      <h3>Nincs találat</h3>
      <p>Próbálj másik SCP-azonosítót, címet vagy keresőkifejezést.</p>
      <button class="button button--ghost button--small" type="button" data-reset>Összes bejegyzés megjelenítése</button>
    </div>
  </section>
</main>"""

    return shell(
        title=f"{SITE['meta']['title']} – {TOTAL} entitásdokumentum",
        description=SITE["meta"]["subtitle"],
        prefix="",
        body=body,
        page_class="page-index",
    )


def mtf_search_blob(item: dict) -> str:
    operations = " ".join(
        f"{operation['title']} {operation['text']}"
        for operation in item["operations"]
    )
    return " ".join(
        [
            item["code"],
            item["name"],
            item["category"],
            item["role"],
            item["motto"],
            *item["equipment"],
            operations,
        ]
    )


def mtf_card(item: dict, index: int) -> str:
    category = MTF_CATEGORY_SHORT[item["category_key"]]
    search_blob = mtf_search_blob(item)
    return f"""
      <a class="card" href="{item['slug']}.html" data-mtf-card data-category="{item['category_key']}" data-search="{esc(search_blob)}" aria-label="MTF {item['code']} – {esc(item['name'])} dosszié megnyitása" style="--i:{index % 12}">
        <span class="card__top">
          <span class="card__id">{esc(item['code'])}</span>
          <span class="card__series">{esc(category)}</span>
        </span>
        <h3 class="card__title">{esc(item['name'])}</h3>
        <span class="card__excerpt">{esc(item['role'])}</span>
        <span class="card__cta">Dosszié megnyitása <span class="card__arrow" aria-hidden="true">→</span></span>
      </a>"""


def build_mtf_index() -> str:
    cards = "".join(mtf_card(item, index) for index, item in enumerate(MTFS))
    category_counts = {
        category["key"]: sum(
            1 for item in MTFS if item["category_key"] == category["key"]
        )
        for category in MTF_CATEGORIES
    }
    chips = [
        f'<button class="chip is-active" type="button" data-mtf-filter="all" aria-pressed="true">Mind <span>{MTF_TOTAL}</span></button>'
    ]
    for category in MTF_CATEGORIES:
        chips.append(
            f'<button class="chip" type="button" data-mtf-filter="{category["key"]}" aria-pressed="false">{esc(MTF_CATEGORY_SHORT[category["key"]])} <span>{category_counts[category["key"]]}</span></button>'
        )
    operations = sum(len(item["operations"]) for item in MTFS)

    body = f"""
<main id="tartalom">
  <section class="hero">
    <div class="wrap hero__inner">
      <p class="kicker"><span class="kicker__line" aria-hidden="true"></span>BELSŐ ARCHÍVUM<span class="kicker__sep">/</span>MTF-EGYSÉGEK</p>
      <h1 class="hero__title">Mobilis<br> <span>feladatcsoportok.</span></h1>
      <p class="hero__lead">{esc(MTF_SITE['meta']['subtitle'])} Az egységek saját dossziéval, jellemző felszereléssel és dokumentált bevetési jelentésekkel rendelkeznek.</p>
      <div class="hero__actions">
        <a class="button button--primary" href="#jegyzek">Dossziék megnyitása <span aria-hidden="true">↓</span></a>
        <a class="button button--ghost" href="../index.html">Vissza az SCP-archívumhoz <span aria-hidden="true">→</span></a>
      </div>
      <dl class="stats">
        <div class="stats__item"><dt>Egység</dt><dd>{MTF_TOTAL:02d}</dd></div>
        <div class="stats__item"><dt>Kategória</dt><dd>{len(MTF_CATEGORIES):02d}</dd></div>
        <div class="stats__item"><dt>Művelet</dt><dd>{operations:02d}</dd></div>
        <div class="stats__item"><dt>Önálló dosszié</dt><dd>{MTF_TOTAL:02d}</dd></div>
      </dl>
    </div>
  </section>

  <div class="wrap">
    <div class="feature-strip" aria-label="Az MTF-archívum jellemzői">
      <div class="feature">
        <span class="feature__num">01</span>
        <div><strong>Húsz szakterület</strong><span>A nyelvi anomáliáktól a mérgekig és rajokig minden terület külön egységekkel rendelkezik.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">02</span>
        <div><strong>Száz önálló dosszié</strong><span>Minden egységhez saját kód, mottó, felszerelés és bevetési jelentés tartozik.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">03</span>
        <div><strong>Kereshető névjegyzék</strong><span>Keresés kódra, névre, kategóriára, felszerelésre és műveletre is.</span></div>
      </div>
    </div>
  </div>

  <section class="archive wrap" id="jegyzek" aria-labelledby="mtf-jegyzek-cim">
    <div class="section-head">
      <div>
        <p class="eyebrow">01 / MTF-JEGYZÉK</p>
        <h2 id="mtf-jegyzek-cim">Az összes egység</h2>
      </div>
      <p class="section-head__note">Válassz egy kategóriát, vagy keress kódra, névre és műveletre. A kártyák teljes felülete kattintható.</p>
    </div>

    <div class="toolbar">
      <div class="searchbox">
        <svg class="searchbox__icon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"></circle><path d="m16 16 4.2 4.2"></path></svg>
        <label class="sr-only" for="mtf-search">Keresés az MTF-archívumban</label>
        <input id="mtf-search" type="search" placeholder="Keresés kódra, névre, kategóriára, műveletre…" autocomplete="off" spellcheck="false" data-mtf-search>
        <kbd class="searchbox__key" aria-hidden="true">/</kbd>
      </div>
      <div class="chips" role="group" aria-label="Szűrés kategória szerint">
        {"".join(chips)}
      </div>
    </div>

    <div class="results-line">
      <p aria-live="polite"><strong data-mtf-count>{MTF_TOTAL}</strong> egység megjelenítve</p>
      <button class="text-button" type="button" data-mtf-reset hidden>Szűrők törlése</button>
    </div>

    <div class="card-grid" data-mtf-grid>
      {cards}
    </div>

    <div class="empty-state" data-mtf-empty hidden>
      <span class="empty-state__code" aria-hidden="true">0 / {MTF_TOTAL:03d}</span>
      <h3>Nincs találat</h3>
      <p>Próbálj másik kódot, nevet, kategóriát vagy műveleti kifejezést.</p>
      <button class="button button--ghost button--small" type="button" data-mtf-reset>Összes egység megjelenítése</button>
    </div>
  </section>
</main>"""

    return shell(
        title=f"MTF-archívum – {MTF_TOTAL} mobilis feladatcsoport // {SITE['meta']['title']}",
        description=MTF_SITE["meta"]["subtitle"],
        prefix="../",
        body=body,
        page_class="page-mtf-index",
        active_nav="mtf",
        extra_scripts=("mtf.js",),
    )


def mtf_pager(item: dict) -> str:
    index = MTFS.index(item)
    previous = MTFS[index - 1] if index > 0 else None
    following = MTFS[index + 1] if index < MTF_TOTAL - 1 else None

    if previous:
        left = f"""
        <a class="pager__link" href="{previous['slug']}.html">
          <span class="pager__dir">← Előző egység</span>
          <span class="pager__id">{esc(previous['code'])}</span>
          <span class="pager__title">{esc(previous['name'])}</span>
        </a>"""
    else:
        left = """
        <a class="pager__link pager__link--archive" href="index.html">
          <span class="pager__dir">← MTF-archívum</span>
          <span class="pager__id">Jegyzék</span>
          <span class="pager__title">Vissza az összes egységhez</span>
        </a>"""

    if following:
        right = f"""
        <a class="pager__link pager__link--next" href="{following['slug']}.html">
          <span class="pager__dir">Következő egység →</span>
          <span class="pager__id">{esc(following['code'])}</span>
          <span class="pager__title">{esc(following['name'])}</span>
        </a>"""
    else:
        right = """
        <a class="pager__link pager__link--next pager__link--archive" href="index.html">
          <span class="pager__dir">MTF-archívum →</span>
          <span class="pager__id">Jegyzék</span>
          <span class="pager__title">Vissza az összes egységhez</span>
        </a>"""

    return f'<nav class="pager" aria-label="Előző és következő MTF-egység">{left}{right}</nav>'


def mtf_category_map(item: dict) -> str:
    relatives = [
        other for other in MTFS if other["category_key"] == item["category_key"]
    ]
    links = []
    for other in relatives:
        if other["code"] == item["code"]:
            links.append(
                f'<a class="map__item is-current" href="{other["slug"]}.html" '
                f'aria-current="page">{esc(other["code"])}</a>'
            )
        else:
            links.append(
                f'<a class="map__item" href="{other["slug"]}.html" '
                f'title="{esc(other["name"])}">{esc(other["code"])}</a>'
            )
    return f"""
<section class="archive-map wrap" aria-labelledby="mtf-kategoria-cim">
  <div class="section-head section-head--compact">
    <div>
      <p class="eyebrow">02 / KATEGÓRIA</p>
      <h2 id="mtf-kategoria-cim">{esc(item['category'])}</h2>
    </div>
    <p class="section-head__note">Az azonos kategóriába tartozó egységek. Az éppen olvasott dosszié kiemelve látható.</p>
  </div>
  <div class="map-groups">
    <div class="map-group">
      <p class="map-group__label">{esc(MTF_CATEGORY_SHORT[item['category_key']])} <span>/ {len(relatives)} EGYSÉG</span></p>
      <div class="map-grid">{"".join(links)}</div>
    </div>
  </div>
</section>"""


def build_mtf_detail(item: dict) -> str:
    paragraphs = "".join(
        f"<p>{esc(paragraph)}</p>" for paragraph in item["description"][1:]
    )
    equipment = "".join(
        f"<li>{esc(entry)}</li>" for entry in item["equipment"]
    )
    operations = "".join(
        f'<div class="mtf-operation"><h3>{esc(operation["title"])}</h3>'
        f'<p>{esc(operation["text"])}</p></div>'
        for operation in item["operations"]
    )
    body = f"""
<main id="tartalom">
  <div class="doc-chrome wrap">
    <nav class="breadcrumb" aria-label="Morzsamenü">
      <a href="../index.html">Archívum</a>
      <span class="breadcrumb__sep" aria-hidden="true">/</span>
      <a href="index.html">MTF</a>
      <span class="breadcrumb__sep" aria-hidden="true">/</span>
      <a href="{item['slug']}.html" aria-current="page">{esc(item['code'])}</a>
    </nav>
    <div class="doc-actions">
      <button class="action-button" type="button" data-copy-link>
        <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="8" y="8" width="11" height="11" rx="1.5"></rect><path d="M16 8V5.5A1.5 1.5 0 0 0 14.5 4h-9A1.5 1.5 0 0 0 4 5.5v9A1.5 1.5 0 0 0 5.5 16H8"></path></svg>
        <span data-copy-label aria-live="polite">Link másolása</span>
      </button>
      <button class="action-button" type="button" data-print>
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 9V4h10v5"></path><rect x="4" y="9" width="16" height="7" rx="1.5"></rect><path d="M7 14h10v6H7z"></path></svg>
        <span>Nyomtatás</span>
      </button>
    </div>
  </div>

  <article class="doc wrap">
    <header class="doc-hero">
      <p class="doc-kicker"><span class="doc-kicker__dot" aria-hidden="true"></span>MTF-DOSSZIÉ<span class="doc-kicker__sep">/</span>{esc(MTF_CATEGORY_SHORT[item['category_key']])}</p>
      <div class="doc-heading">
        <span class="doc-id">{esc(item['code'])}</span>
        <h1>{esc(item['name'])}</h1>
      </div>
      <dl class="doc-meta">
        <div><dt>Kód</dt><dd>{esc(item['code'])}</dd></div>
        <div><dt>Kategória</dt><dd>{esc(item['category'])}</dd></div>
        <div><dt>Alapítás</dt><dd>{esc(item['founded'])}</dd></div>
        <div><dt>Létszám</dt><dd>{esc(item['strength'])}</dd></div>
      </dl>
    </header>

    <div class="doc-layout">
      <div class="doc-layout__main">
        <section class="panel prose" aria-labelledby="mtf-dosszie-cim">
          <div class="panel-head">
            <span class="panel-head__num">01</span>
            <h2 id="mtf-dosszie-cim">Dosszié</h2>
            <span class="panel-head__rule" aria-hidden="true"></span>
          </div>
          <p class="doc-lead">{esc(item['role'])}</p>
          {paragraphs}
          <div class="mtf-subsection">
            <h3>Felszerelés</h3>
            <ul class="doc-list">{equipment}</ul>
          </div>
          <div class="mtf-subsection">
            <h3>Ismert műveletek</h3>
            {operations}
          </div>
        </section>

        {mtf_pager(item)}
      </div>

      <aside class="doc-side" aria-label="Az MTF adatai">
        <section class="panel side-panel">
          <div class="panel-head">
            <span class="panel-head__num">02</span>
            <h2>Adatok</h2>
          </div>
          <dl class="detail-list">
            <div><dt>Kód</dt><dd>{esc(item['code'])}</dd></div>
            <div><dt>Kategória</dt><dd>{esc(MTF_CATEGORY_SHORT[item['category_key']])}</dd></div>
            <div><dt>Státusz</dt><dd>{esc(item['status'])}</dd></div>
            <div><dt>Veszteség</dt><dd>{esc(item['losses'])}</dd></div>
          </dl>
        </section>

        <section class="panel side-panel">
          <div class="panel-head">
            <span class="panel-head__num">03</span>
            <h2>Mottó</h2>
          </div>
          <blockquote class="mtf-motto">„{esc(item['motto'])}”</blockquote>
        </section>
      </aside>
    </div>
  </article>

  {mtf_category_map(item)}
</main>"""

    return shell(
        title=f"MTF {item['code']} – {item['name']} // {MTF_SITE['meta']['title']}",
        description=f"MTF {item['code']} – {item['name']}. {item['category']}. {item['role']}",
        prefix="../",
        body=body,
        page_class="page-mtf-detail",
        active_nav="mtf",
    )


def pager(item: dict) -> str:
    idx = IDS.index(item["id"])
    prev_item = SCPS[idx - 1] if idx > 0 else None
    next_item = SCPS[idx + 1] if idx < TOTAL - 1 else None

    if prev_item:
        left = f"""
        <a class="pager__link" href="../scp/scp-{prev_item['id']}.html">
          <span class="pager__dir">← Előző dokumentum</span>
          <span class="pager__id">SCP-{prev_item['id']}</span>
          <span class="pager__title">{esc(prev_item['title'])}</span>
        </a>"""
    else:
        left = """
        <a class="pager__link pager__link--archive" href="../index.html#jegyzek">
          <span class="pager__dir">← Archívum</span>
          <span class="pager__id">Jegyzék</span>
          <span class="pager__title">Vissza az összes entitáshoz</span>
        </a>"""

    if next_item:
        right = f"""
        <a class="pager__link pager__link--next" href="../scp/scp-{next_item['id']}.html">
          <span class="pager__dir">Következő dokumentum →</span>
          <span class="pager__id">SCP-{next_item['id']}</span>
          <span class="pager__title">{esc(next_item['title'])}</span>
        </a>"""
    else:
        right = """
        <a class="pager__link pager__link--next pager__link--archive" href="../index.html#jegyzek">
          <span class="pager__dir">Archívum →</span>
          <span class="pager__id">Jegyzék</span>
          <span class="pager__title">Vissza az összes entitáshoz</span>
        </a>"""

    return f'<nav class="pager" aria-label="Előző és következő dokumentum">{left}{right}</nav>'


def archive_map(current_id: str) -> str:
    groups = []
    for key in ("early", "late"):
        series = SERIES[key]
        links = []
        for sid in IDS:
            if series_key(sid) != key:
                continue
            target_title = esc(BY_ID[sid]["title"])
            if sid == current_id:
                attr = ' class="map__item is-current" aria-current="page"'
            else:
                attr = ' class="map__item"'
            links.append(
                f'<a{attr} href="../scp/scp-{sid}.html" '
                f'title="SCP-{sid} – {target_title}" '
                f'aria-label="SCP-{sid} – {target_title}">SCP-{sid}</a>'
            )
        groups.append(
            f'<div class="map-group">'
            f'<p class="map-group__label">{series["range"]} <span>/ {series["upper"]}</span></p>'
            f'<div class="map-grid">{"".join(links)}</div>'
            f"</div>"
        )

    return f"""
<section class="archive-map wrap" aria-labelledby="terkep-cim">
  <div class="section-head section-head--compact">
    <div>
      <p class="eyebrow">03 / ARCHÍVUMTÉRKÉP</p>
      <h2 id="terkep-cim">Minden SCP-azonosító</h2>
    </div>
    <p class="section-head__note">Bármelyik azonosítóra ugorhatsz innen is. Az éppen olvasott dokumentum kiemelve látható.</p>
  </div>
  <div class="map-groups">
    {"".join(groups)}
  </div>
</section>"""


def build_detail(item: dict) -> str:
    sid = item["id"]
    idx = IDS.index(sid)
    key = series_key(sid)
    series = SERIES[key]
    obj_class = item_class(item)
    outgoing = OUTGOING[sid]
    incoming = INCOMING[sid]
    class_kicker = (
        f'<span class="doc-kicker__sep">/</span>{obj_class.upper()}'
        if obj_class
        else ""
    )

    body = f"""
<main id="tartalom">
  <div class="doc-chrome wrap">
    <nav class="breadcrumb" aria-label="Morzsamenü">
      <a href="../index.html">Archívum</a>
      <span class="breadcrumb__sep" aria-hidden="true">/</span>
      <a href="../scp/scp-{sid}.html" aria-current="page">SCP-{sid}</a>
    </nav>
    <div class="doc-actions">
      <button class="action-button" type="button" data-copy-link>
        <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="8" y="8" width="11" height="11" rx="1.5"></rect><path d="M16 8V5.5A1.5 1.5 0 0 0 14.5 4h-9A1.5 1.5 0 0 0 4 5.5v9A1.5 1.5 0 0 0 5.5 16H8"></path></svg>
        <span data-copy-label aria-live="polite">Link másolása</span>
      </button>
      <button class="action-button" type="button" data-print>
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 9V4h10v5"></path><rect x="4" y="9" width="16" height="7" rx="1.5"></rect><path d="M7 14h10v6H7z"></path></svg>
        <span>Nyomtatás</span>
      </button>
    </div>
  </div>

  <article class="doc wrap">
    <header class="doc-hero">
      <p class="doc-kicker"><span class="doc-kicker__dot" aria-hidden="true"></span>ENTITÁSDOKUMENTUM<span class="doc-kicker__sep">/</span>{series['upper']}{class_kicker}</p>
      <div class="doc-heading">
        <span class="doc-id">SCP-{sid}</span>
        <h1>{esc(item['title'])}</h1>
      </div>
      <dl class="doc-meta">
        <div><dt>Azonosító</dt><dd><a class="meta-link" href="../scp/scp-{sid}.html" aria-current="page">SCP-{sid}</a></dd></div>
        <div><dt>Sorozat</dt><dd>{series['label']} <small>{series['range']}</small></dd></div>
        <div><dt>Pozíció</dt><dd>{sid} <small>/ {IDS[-1]}</small></dd></div>
        <div><dt>Státusz</dt><dd><span class="status-pill">Archivált</span></dd></div>
      </dl>
    </header>

    <div class="doc-layout">
      <div class="doc-layout__main">
        <section class="panel prose" aria-labelledby="leiras-cim">
          <div class="panel-head">
            <span class="panel-head__num">01</span>
            <h2 id="leiras-cim">Dokumentáció</h2>
            <span class="panel-head__rule" aria-hidden="true"></span>
          </div>
          {render_body(item, "../")}
          <p class="link-note">
            <span class="link-note__mark" aria-hidden="true">↗</span>
            A szövegben szereplő minden SCP-azonosító automatikusan a saját dokumentumoldalára mutat.
          </p>
        </section>

        {pager(item)}
      </div>

      <aside class="doc-side" aria-label="Dokumentum adatai és hivatkozások">
        <section class="panel side-panel">
          <div class="panel-head">
            <span class="panel-head__num">02</span>
            <h2>Adatok</h2>
          </div>
          <dl class="detail-list">
            <div><dt>Azonosító</dt><dd>SCP-{sid}</dd></div>
            <div><dt>Sorozat</dt><dd>{series['label']}</dd></div>
            {f'<div><dt>Osztály</dt><dd>{obj_class}</dd></div>' if obj_class else ''}
            <div><dt>Oldal</dt><dd>{idx + 1} / {TOTAL}</dd></div>
            <div><dt>Kimenő link</dt><dd>{len(outgoing)}</dd></div>
            <div><dt>Bejövő link</dt><dd>{len(incoming)}</dd></div>
          </dl>
        </section>

        <section class="panel side-panel">
          <div class="panel-head">
            <span class="panel-head__num">03</span>
            <h2>Hivatkozások</h2>
          </div>
          <div class="ref-block">
            <p class="ref-block__label">Kimenő <span>{len(outgoing)}</span></p>
            {ref_list(outgoing, '../', 'Ez a dokumentum nem hivatkozik másik SCP-azonosítóra.')}
          </div>
          <div class="ref-block">
            <p class="ref-block__label">Bejövő <span>{len(incoming)}</span></p>
            {ref_list(incoming, '../', 'Jelenleg nem hivatkozik rá másik dokumentum.')}
          </div>
        </section>
      </aside>
    </div>
  </article>

  {archive_map(sid)}
</main>"""

    return shell(
        title=f"SCP-{sid} – {item['title']} // {SITE['meta']['title']}",
        description=f"SCP-{sid} – {item['title']}. {series['label']}, {series['range']}. Az SCP Entitásarchívum önálló dokumentumoldala.",
        prefix="../",
        body=body,
        active_id=sid,
        page_class="page-detail",
    )


def build_404() -> str:
    body = """
<main id="tartalom" class="notfound wrap">
  <p class="eyebrow">HIBA / 404</p>
  <p class="notfound__code" aria-hidden="true">404</p>
  <h1>Az entitás nincs meg.</h1>
  <p>A keresett dokumentum nem található az archívumban. Lehet, hogy másik azonosítóra gondoltál, vagy a hivatkozás elavult.</p>
  <div class="hero__actions">
    <a class="button button--primary" href="index.html">Vissza az archívumhoz <span aria-hidden="true">→</span></a>
    <a class="button button--ghost" href="scp/scp-001.html">SCP-001 megnyitása</a>
  </div>
</main>"""

    return shell(
        title=f"404 – Az entitás nincs meg // {SITE['meta']['title']}",
        description="A keresett SCP-dokumentum nem található.",
        prefix="",
        body=body,
        page_class="page-404",
    )


def main() -> None:
    if len(IDS) != len(set(IDS)):
        raise SystemExit("Hiba: ismétlődő SCP-azonosító a data/scps.json fájlban.")
    for sid in IDS:
        if not re.fullmatch(r"\d{3,4}", sid):
            raise SystemExit(f"Hiba: érvénytelen azonosító: {sid!r} (három- vagy négyjegyű szám kell).")
    if len(MTFS) != len({item["code"] for item in MTFS}):
        raise SystemExit("Hiba: ismétlődő MTF-kód a data/mtf.json fájlban.")

    out_dir = ROOT / "scp"
    out_dir.mkdir(exist_ok=True)
    for old in out_dir.glob("scp-*.html"):
        old.unlink()

    mtf_dir = ROOT / "mtf"
    mtf_dir.mkdir(exist_ok=True)
    for old in mtf_dir.glob("*.html"):
        old.unlink()

    (ROOT / "index.html").write_text(build_index(), encoding="utf-8")
    (ROOT / "404.html").write_text(build_404(), encoding="utf-8")
    (mtf_dir / "index.html").write_text(build_mtf_index(), encoding="utf-8")

    for item in SCPS:
        (out_dir / f"scp-{item['id']}.html").write_text(
            build_detail(item), encoding="utf-8"
        )
    for item in MTFS:
        (mtf_dir / f"{item['slug']}.html").write_text(
            build_mtf_detail(item), encoding="utf-8"
        )

    print(
        f"Kész: 1 index, 1 404, {TOTAL} dokumentumoldal, "
        f"1 MTF-index és {MTF_TOTAL} MTF-dosszié."
    )
    print(f"Kimenő egyedi hivatkozások: {TOTAL_LINKS}")
    print(f"Könyvtár: {ROOT}")


if __name__ == "__main__":
    main()
