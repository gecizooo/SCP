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

DEVIL_FILE = ROOT / "data" / "devils.json"
DEVIL_SITE = json.loads(DEVIL_FILE.read_text(encoding="utf-8"))
DEVILS = DEVIL_SITE["devils"]
DEVIL_BY_CODE = {item["code"]: item for item in DEVILS}
DEVIL_TOTAL = len(DEVILS)
DEVIL_CLASSES = ("Safe", "Euclid", "Keter")

COUNCIL_FILE = ROOT / "data" / "councils.json"
COUNCIL_SITE = json.loads(COUNCIL_FILE.read_text(encoding="utf-8"))
COUNCILS = COUNCIL_SITE["councils"]
COUNCIL_BY_CODE = {item["code"]: item for item in COUNCILS}
COUNCIL_TOTAL = len(COUNCILS)

DIMENSION_FILE = ROOT / "data" / "interdimensional.json"
DIMENSION_SITE = json.loads(DIMENSION_FILE.read_text(encoding="utf-8"))
DIMENSION_SCPS = DIMENSION_SITE["scps"]
DIMENSION_BY_ID = {item["id"]: item for item in DIMENSION_SCPS}
DIMENSION_TOTAL = len(DIMENSION_SCPS)
DIMENSION_CLASSES = ("Safe", "Euclid", "Keter")

PC_FILE = ROOT / "data" / "pcs.json"
PC_SITE = json.loads(PC_FILE.read_text(encoding="utf-8"))
PCS = PC_SITE["pcs"]
PC_BY_CODE = {item["code"]: item for item in PCS}
PC_TOTAL = len(PCS)
PC_CLASSES = ("Safe", "Euclid", "Keter")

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
        elif sid in DIMENSION_BY_ID:
            result.append(
                f'<a class="scp-ref" href="{prefix}dimension/scp-{sid}.html">SCP-{sid}</a>'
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
    devil_current = ' aria-current="page"' if active_nav == "devil" else ""
    pc_current = ' aria-current="page"' if active_nav == "pc" else ""
    council_current = ' aria-current="page"' if active_nav == "council" else ""
    dimension_current = ' aria-current="page"' if active_nav == "dimension" else ""

    return f"""
<header class="site-header">
  <div class="wrap site-header__inner">
    <a class="brand" href="{prefix}index.html" aria-label="SCP Entitásarchívum – főoldal">
      <span class="brand__mark brand__mark--logo" aria-hidden="true"><img src="{prefix}assets/scp-logo.svg" alt=""></span>
      <span class="brand__text"><strong>SCP</strong><small>ENTITÁS-ARCHÍVUM</small></span>
    </a>
    <nav class="site-nav" aria-label="Fő navigáció">
      <a class="site-nav__link" href="{prefix}index.html"{archive_current}>Archívum</a>
      <a class="site-nav__link" href="{prefix}index.html#jegyzek">Jegyzék</a>
      <a class="site-nav__link" href="{prefix}mtf/index.html"{mtf_current}>MTF</a>
      <a class="site-nav__link" href="{prefix}devil/index.html"{devil_current}>SCP-DEVIL</a>
      <a class="site-nav__link" href="{prefix}pc/index.html"{pc_current}>SCP-PC</a>
      <a class="site-nav__link" href="{prefix}council/index.html"{council_current}>Tanácsok</a>
      <a class="site-nav__link" href="{prefix}dimension/index.html"{dimension_current}>Dimenzió</a>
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
      <span class="site-footer__sigil" aria-hidden="true"><img src="{prefix}assets/scp-logo.svg" alt=""></span>
      <div>
        <strong>Entitásarchívum</strong>
        <span>{TOTAL} SCP · {MTF_TOTAL} MTF · {DEVIL_TOTAL} SCP-DEVIL · {PC_TOTAL} SCP-PC · {COUNCIL_TOTAL} tanács · {DIMENSION_TOTAL} interdimenziós</span>
      </div>
    </div>
    <p class="site-footer__note">Rajongói archívum. Nem hivatalos SCP Foundation- és Chainsaw Man-kiadvány.</p>
    <div class="site-footer__links">
      <a href="{prefix}index.html">Archívum</a>
      <a href="{prefix}mtf/index.html">MTF</a>
      <a href="{prefix}devil/index.html">SCP-DEVIL</a>
      <a href="{prefix}pc/index.html">SCP-PC</a>
      <a href="{prefix}council/index.html">Tanácsok</a>
      <a href="{prefix}dimension/index.html">Dimenzió</a>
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
      <p class="kicker"><img class="kicker__logo" src="assets/scp-logo.svg" alt=""><span class="kicker__line" aria-hidden="true"></span>BELSŐ ARCHÍVUM<span class="kicker__sep">/</span>SCP-{IDS[0]} — SCP-{IDS[-1]}</p>
      <h1 class="hero__title">Minden entitás.<br> <span>Egy archívum.</span></h1>
      <p class="hero__lead">{esc(SITE['meta']['subtitle'])} Minden SCP-azonosító saját dokumentumoldalra vezet, a szövegen belüli kereszthivatkozások pedig automatikusan követhetők.</p>
      <div class="hero__actions">
        <a class="button button--primary" href="#jegyzek">Jegyzék megnyitása <span aria-hidden="true">↓</span></a>
        <a class="button button--ghost" href="scp/scp-001.html">SCP-001 megnyitása <span aria-hidden="true">→</span></a>
        <a class="button button--ghost" href="mtf/index.html">MTF-egységek <span aria-hidden="true">→</span></a>
        <a class="button button--ghost" href="devil/index.html">SCP-DEVIL <span aria-hidden="true">→</span></a>
        <a class="button button--ghost" href="pc/index.html">SCP-PC <span aria-hidden="true">→</span></a>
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

  <section class="wrap section-hub" aria-labelledby="szekciok-cim">
    <div class="section-head section-head--compact">
      <div>
        <p class="eyebrow">KÜLÖN SZEKCIÓK</p>
        <h2 id="szekciok-cim">Az archívum további részei</h2>
      </div>
      <p class="section-head__note">A fő SCP-jegyzéken kívül öt önálló szekció érhető el. Mindegyik saját dossziékkal és keresővel rendelkezik.</p>
    </div>
    <div class="hub-grid">
      <a class="hub-card" href="mtf/index.html">
        <span class="hub-card__meta">{MTF_TOTAL:02d} egység</span>
        <strong>MTF-egységek</strong>
        <span>Mobilis feladatcsoportok kategóriákra bontva.</span>
        <span class="hub-card__arrow" aria-hidden="true">→</span>
      </a>
      <a class="hub-card" href="devil/index.html">
        <span class="hub-card__meta">{DEVIL_TOTAL:02d} ördög</span>
        <strong>SCP-DEVIL</strong>
        <span>Chainsaw Man ihlette ördögdossziék külön azonosítókkal.</span>
        <span class="hub-card__arrow" aria-hidden="true">→</span>
      </a>
      <a class="hub-card" href="pc/index.html">
        <span class="hub-card__meta">{PC_TOTAL:02d} dosszié</span>
        <strong>SCP-PC</strong>
        <span>Reset-hurkok, szerver-szellemek és újraindítási anomáliák.</span>
        <span class="hub-card__arrow" aria-hidden="true">→</span>
      </a>
      <a class="hub-card" href="council/index.html">
        <span class="hub-card__meta">{COUNCIL_TOTAL:02d} tanács</span>
        <strong>Tanácsok</strong>
        <span>O3, O5, O7, O9 és O11 – öt külön tanács, öt hatáskör.</span>
        <span class="hub-card__arrow" aria-hidden="true">→</span>
      </a>
      <a class="hub-card" href="dimension/index.html">
        <span class="hub-card__meta">{DIMENSION_TOTAL:02d} entitás</span>
        <strong>Interdimensionális</strong>
        <span>SCP-1001–1010 és SCP-3011–3100 – külön szekció a dimenziók határáról.</span>
        <span class="hub-card__arrow" aria-hidden="true">→</span>
      </a>
    </div>
  </section>

  <section class="archive wrap" id="jegyzek" aria-labelledby="jegyzek-cim">
    <div class="section-head">
      <div>
        <p class="eyebrow">01 / JEGYZÉK</p>
        <h2 id="jegyzek-cim">Az összes entitás</h2>
      </div>
      <p class="section-head__note">Válassz egy azonosítót, vagy szűrj sorozat és szöveg alapján. A kártyák teljes felülete kattintható. Az MTF, SCP-DEVIL, SCP-PC, a Tanácsok és az Interdimensionális szekció külön érhető el: <a class="meta-link" href="mtf/index.html">MTF →</a> · <a class="meta-link" href="devil/index.html">SCP-DEVIL →</a> · <a class="meta-link" href="pc/index.html">SCP-PC →</a> · <a class="meta-link" href="council/index.html">Tanácsok →</a> · <a class="meta-link" href="dimension/index.html">Dimenzió →</a></p>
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
      <p class="kicker"><img class="kicker__logo" src="../assets/scp-logo.svg" alt=""><span class="kicker__line" aria-hidden="true"></span>BELSŐ ARCHÍVUM<span class="kicker__sep">/</span>MTF-EGYSÉGEK</p>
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
      <p class="doc-kicker"><img class="doc-kicker__logo" src="../assets/scp-logo.svg" alt="">MTF-DOSSZIÉ<span class="doc-kicker__sep">/</span>{esc(MTF_CATEGORY_SHORT[item['category_key']])}</p>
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


def devil_search_blob(item: dict) -> str:
    return " ".join(
        [
            item["code"],
            item["name"],
            item.get("alias", ""),
            item.get("concept", ""),
            item.get("danger_class", ""),
            item.get("role", ""),
            item.get("motto", ""),
            item.get("quote", ""),
            *[str(ability) for ability in item.get("abilities", [])],
            *[str(contract) for contract in item.get("contracts", [])],
        ]
    )


def devil_card(item: dict, index: int) -> str:
    return f"""
      <a class="card" href="{item['slug']}.html" data-devil-card data-class="{esc(item['danger_class'])}" data-search="{esc(devil_search_blob(item))}" aria-label="{esc(item['code'])} – {esc(item['name'])} dosszié megnyitása" style="--i:{index % 12}">
        <span class="card__top">
          <span class="card__id">{esc(item['code'])}</span>
          <span class="card__series">{esc(item['danger_class'].upper())}</span>
        </span>
        <h3 class="card__title">{esc(item['name'])}</h3>
        <span class="card__excerpt">{esc(item.get('role', ''))}</span>
        <span class="card__cta">Dosszié megnyitása <span class="card__arrow" aria-hidden="true">→</span></span>
      </a>"""


def build_devil_index() -> str:
    cards = "".join(devil_card(item, index) for index, item in enumerate(DEVILS))
    class_counts = {
        danger_class: sum(
            1 for item in DEVILS if item["danger_class"] == danger_class
        )
        for danger_class in DEVIL_CLASSES
    }
    chips = [
        f'<button class="chip is-active" type="button" data-devil-filter="all" aria-pressed="true">Mind <span>{DEVIL_TOTAL}</span></button>'
    ]
    for danger_class in DEVIL_CLASSES:
        chips.append(
            f'<button class="chip" type="button" data-devil-filter="{danger_class}" aria-pressed="false">{danger_class.upper()} <span>{class_counts[danger_class]}</span></button>'
        )

    body = f"""
<main id="tartalom">
  <section class="hero">
    <div class="wrap hero__inner">
      <p class="kicker"><img class="kicker__logo" src="../assets/scp-logo.svg" alt=""><span class="kicker__line" aria-hidden="true"></span>BELSŐ ARCHÍVUM<span class="kicker__sep">/</span>SCP-DEVIL</p>
      <h1 class="hero__title">A félelem<br> <span>ördögei.</span></h1>
      <p class="hero__lead">{esc(DEVIL_SITE['meta']['subtitle'])} A Chainsaw Man univerzum ihlette dossziék SCP-stílusban, saját SCP-DEVIL azonosítókkal és szerződéses jegyzetekkel.</p>
      <div class="hero__actions">
        <a class="button button--primary" href="#jegyzek">Dossziék megnyitása <span aria-hidden="true">↓</span></a>
        <a class="button button--ghost" href="../index.html">Vissza az SCP-archívumhoz <span aria-hidden="true">→</span></a>
      </div>
      <dl class="stats">
        <div class="stats__item"><dt>Entitás</dt><dd>{DEVIL_TOTAL:02d}</dd></div>
        <div class="stats__item"><dt>Osztály</dt><dd>{len(DEVIL_CLASSES):02d}</dd></div>
        <div class="stats__item"><dt>Dosszié</dt><dd>{DEVIL_TOTAL:02d}</dd></div>
        <div class="stats__item"><dt>Univerzum</dt><dd>01</dd></div>
      </dl>
    </div>
  </section>

  <div class="wrap">
    <div class="feature-strip" aria-label="Az SCP-DEVIL szekció jellemzői">
      <div class="feature">
        <span class="feature__num">01</span>
        <div><strong>Chainsaw Man ihlette</strong><span>Félelemből született ördögök, szerződések és hibrid hordozók.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">02</span>
        <div><strong>SCP-stílusú dossziék</strong><span>Leírás, képességek, tárolási eljárás és ismert szerződések.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">03</span>
        <div><strong>Külön azonosítók</strong><span>Az SCP-DEVIL sorozat nem keveredik a numerikus SCP-azonosítókkal.</span></div>
      </div>
    </div>
  </div>

  <section class="archive wrap" id="jegyzek" aria-labelledby="devil-jegyzek-cim">
    <div class="section-head">
      <div>
        <p class="eyebrow">01 / SCP-DEVIL JEGYZÉK</p>
        <h2 id="devil-jegyzek-cim">Az összes ördög</h2>
      </div>
      <p class="section-head__note">Válassz veszélyességi osztályt, vagy keress névre, fogalomra és képességre. A kártyák teljes felülete kattintható.</p>
    </div>

    <div class="toolbar">
      <div class="searchbox">
        <svg class="searchbox__icon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"></circle><path d="m16 16 4.2 4.2"></path></svg>
        <label class="sr-only" for="devil-search">Keresés az SCP-DEVIL archívumban</label>
        <input id="devil-search" type="search" placeholder="Keresés névre, fogalomra, képességre…" autocomplete="off" spellcheck="false" data-devil-search>
        <kbd class="searchbox__key" aria-hidden="true">/</kbd>
      </div>
      <div class="chips" role="group" aria-label="Szűrés veszélyességi osztály szerint">
        {"".join(chips)}
      </div>
    </div>

    <div class="results-line">
      <p aria-live="polite"><strong data-devil-count>{DEVIL_TOTAL}</strong> ördög megjelenítve</p>
      <button class="text-button" type="button" data-devil-reset hidden>Szűrők törlése</button>
    </div>

    <div class="card-grid" data-devil-grid>
      {cards}
    </div>

    <div class="empty-state" data-devil-empty hidden>
      <span class="empty-state__code" aria-hidden="true">0 / {DEVIL_TOTAL:03d}</span>
      <h3>Nincs találat</h3>
      <p>Próbálj másik nevet, fogalmat, képességet vagy veszélyességi osztályt.</p>
      <button class="button button--ghost button--small" type="button" data-devil-reset>Összes ördög megjelenítése</button>
    </div>

    <p class="franchise-note">{esc(DEVIL_SITE['meta']['disclaimer'])}</p>
  </section>
</main>"""

    return shell(
        title=f"SCP-DEVIL – {DEVIL_TOTAL} ördög // {SITE['meta']['title']}",
        description=DEVIL_SITE["meta"]["subtitle"],
        prefix="../",
        body=body,
        page_class="page-devil-index",
        active_nav="devil",
        extra_scripts=("devil.js",),
    )


def devil_pager(item: dict) -> str:
    index = DEVILS.index(item)
    previous = DEVILS[index - 1] if index > 0 else None
    following = DEVILS[index + 1] if index < DEVIL_TOTAL - 1 else None

    if previous:
        left = f"""
        <a class="pager__link" href="{previous['slug']}.html">
          <span class="pager__dir">← Előző ördög</span>
          <span class="pager__id">{esc(previous['code'])}</span>
          <span class="pager__title">{esc(previous['name'])}</span>
        </a>"""
    else:
        left = """
        <a class="pager__link pager__link--archive" href="index.html">
          <span class="pager__dir">← SCP-DEVIL</span>
          <span class="pager__id">Jegyzék</span>
          <span class="pager__title">Vissza az összes ördöghöz</span>
        </a>"""

    if following:
        right = f"""
        <a class="pager__link pager__link--next" href="{following['slug']}.html">
          <span class="pager__dir">Következő ördög →</span>
          <span class="pager__id">{esc(following['code'])}</span>
          <span class="pager__title">{esc(following['name'])}</span>
        </a>"""
    else:
        right = """
        <a class="pager__link pager__link--next pager__link--archive" href="index.html">
          <span class="pager__dir">SCP-DEVIL →</span>
          <span class="pager__id">Jegyzék</span>
          <span class="pager__title">Vissza az összes ördöghöz</span>
        </a>"""

    return f'<nav class="pager" aria-label="Előző és következő SCP-DEVIL">{left}{right}</nav>'


def devil_map(item: dict) -> str:
    groups = []
    for danger_class in DEVIL_CLASSES:
        relatives = [
            devil for devil in DEVILS if devil["danger_class"] == danger_class
        ]
        links = []
        for devil in relatives:
            if devil["code"] == item["code"]:
                links.append(
                    f'<a class="map__item is-current" href="{devil["slug"]}.html" '
                    f'aria-current="page">{esc(devil["code"])}</a>'
                )
            else:
                links.append(
                    f'<a class="map__item" href="{devil["slug"]}.html" '
                    f'title="{esc(devil["name"])}">{esc(devil["code"])}</a>'
                )
        groups.append(
            f'<div class="map-group">'
            f'<p class="map-group__label">{danger_class.upper()} <span>/ {len(relatives)} ÖRDÖG</span></p>'
            f'<div class="map-grid">{"".join(links)}</div>'
            f"</div>"
        )

    return f"""
<section class="archive-map wrap" aria-labelledby="devil-terkep-cim">
  <div class="section-head section-head--compact">
    <div>
      <p class="eyebrow">02 / VESZÉLYESSÉGI OSZTÁLYOK</p>
      <h2 id="devil-terkep-cim">Minden SCP-DEVIL</h2>
    </div>
    <p class="section-head__note">Az éppen olvasott ördög kiemelve látható.</p>
  </div>
  <div class="map-groups">
    {"".join(groups)}
  </div>
</section>"""


def build_devil_detail(item: dict) -> str:
    paragraphs = "".join(
        f"<p>{esc(paragraph)}</p>" for paragraph in item["description"][1:]
    )
    abilities = "".join(
        f"<li>{esc(ability)}</li>" for ability in item["abilities"]
    )
    contracts = "".join(
        f"<li>{esc(contract)}</li>" for contract in item["contracts"]
    )
    body = f"""
<main id="tartalom">
  <div class="doc-chrome wrap">
    <nav class="breadcrumb" aria-label="Morzsamenü">
      <a href="../index.html">Archívum</a>
      <span class="breadcrumb__sep" aria-hidden="true">/</span>
      <a href="index.html">SCP-DEVIL</a>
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
      <p class="doc-kicker"><img class="doc-kicker__logo" src="../assets/scp-logo.svg" alt="">SCP-DEVIL<span class="doc-kicker__sep">/</span>CHAINSAW MAN UNIVERZUM</p>
      <div class="doc-heading">
        <span class="doc-id">{esc(item['code'])}</span>
        <h1>{esc(item['name'])}</h1>
      </div>
      <dl class="doc-meta">
        <div><dt>Kód</dt><dd>{esc(item['code'])}</dd></div>
        <div><dt>Veszélyességi osztály</dt><dd><span class="danger-pill danger-pill--{item['danger_class'].lower()}">{esc(item['danger_class'])}</span></dd></div>
        <div><dt>Eredet</dt><dd>Chainsaw Man univerzum</dd></div>
        <div><dt>Státusz</dt><dd>{esc(item['status'])}</dd></div>
      </dl>
    </header>

    <div class="doc-layout">
      <div class="doc-layout__main">
        <section class="panel prose" aria-labelledby="devil-dosszie-cim">
          <div class="panel-head">
            <span class="panel-head__num">01</span>
            <h2 id="devil-dosszie-cim">Dosszié</h2>
            <span class="panel-head__rule" aria-hidden="true"></span>
          </div>
          <p class="doc-lead">{esc(item['description'][0])}</p>
          {paragraphs}
          <div class="mtf-subsection">
            <h3>Képességek</h3>
            <ul class="doc-list">{abilities}</ul>
          </div>
          <div class="mtf-subsection">
            <h3>Tárolási eljárás</h3>
            <p>{esc(item['containment'])}</p>
          </div>
          <div class="mtf-subsection">
            <h3>Ismert szerződések</h3>
            <ul class="doc-list">{contracts}</ul>
          </div>
          <p class="franchise-note">{esc(DEVIL_SITE['meta']['disclaimer'])}</p>
        </section>

        {devil_pager(item)}
      </div>

      <aside class="doc-side" aria-label="Az SCP-DEVIL adatai">
        <section class="panel side-panel">
          <div class="panel-head">
            <span class="panel-head__num">02</span>
            <h2>Adatok</h2>
          </div>
          <dl class="detail-list">
            <div><dt>Kód</dt><dd>{esc(item['code'])}</dd></div>
            <div><dt>Osztály</dt><dd>{esc(item['danger_class'])}</dd></div>
            <div><dt>Státusz</dt><dd>{esc(item['status'])}</dd></div>
            <div><dt>Félelem</dt><dd>{esc(item['concept'])}</dd></div>
          </dl>
        </section>

        <section class="panel side-panel">
          <div class="panel-head">
            <span class="panel-head__num">03</span>
            <h2>Idézet</h2>
          </div>
          <blockquote class="mtf-motto">„{esc(item['quote'])}”</blockquote>
        </section>
      </aside>
    </div>
  </article>

  {devil_map(item)}
</main>"""

    return shell(
        title=f"{item['code']} – {item['name']} // {DEVIL_SITE['meta']['title']}",
        description=f"{item['code']} – {item['name']}. {item['concept']}. {item['role']}",
        prefix="../",
        body=body,
        page_class="page-devil-detail",
        active_nav="devil",
    )


def pc_search_blob(item: dict) -> str:
    return " ".join(
        [
            item["code"],
            item["name"],
            item.get("alias", ""),
            item.get("concept", ""),
            item.get("danger_class", ""),
            item.get("status", ""),
            item.get("role", ""),
            item.get("quote", ""),
            *[str(ability) for ability in item.get("abilities", [])],
            *[str(line) for line in item.get("logs", [])],
        ]
    )


def pc_card(item: dict, index: int) -> str:
    return f"""
      <a class="card" href="{item['slug']}.html" data-pc-card data-class="{esc(item['danger_class'])}" data-search="{esc(pc_search_blob(item))}" aria-label="{esc(item['code'])} – {esc(item['name'])} dosszié megnyitása" style="--i:{index % 12}">
        <span class="card__top">
          <span class="card__id">{esc(item['code'])}</span>
          <span class="card__series">{esc(item['danger_class'].upper())}</span>
        </span>
        <h3 class="card__title">{esc(item['name'])}</h3>
        <span class="card__excerpt">{esc(item.get('role', ''))}</span>
        <span class="card__cta">Dosszié megnyitása <span class="card__arrow" aria-hidden="true">→</span></span>
      </a>"""


def build_pc_index() -> str:
    cards = "".join(pc_card(item, index) for index, item in enumerate(PCS))
    class_counts = {
        danger_class: sum(
            1 for item in PCS if item["danger_class"] == danger_class
        )
        for danger_class in PC_CLASSES
    }
    chips = [
        f'<button class="chip is-active" type="button" data-pc-filter="all" aria-pressed="true">Mind <span>{PC_TOTAL}</span></button>'
    ]
    for danger_class in PC_CLASSES:
        chips.append(
            f'<button class="chip" type="button" data-pc-filter="{danger_class}" aria-pressed="false">{danger_class.upper()} <span>{class_counts[danger_class]}</span></button>'
        )

    body = f"""
<main id="tartalom">
  <section class="hero">
    <div class="wrap hero__inner">
      <p class="kicker"><img class="kicker__logo" src="../assets/scp-logo.svg" alt=""><span class="kicker__line" aria-hidden="true"></span>BELSŐ ARCHÍVUM<span class="kicker__sep">/</span>SCP-PC</p>
      <h1 class="hero__title">A resetek<br> <span>archívuma.</span></h1>
      <p class="hero__lead">{esc(PC_SITE['meta']['subtitle'])} Számítógépek, szerverek, boot-folyamatok és visszaállítási pontok SCP-stílusú dossziékban, saját SCP-PC azonosítókkal.</p>
      <div class="hero__actions">
        <a class="button button--primary" href="#jegyzek">Dossziék megnyitása <span aria-hidden="true">↓</span></a>
        <a class="button button--ghost" href="../index.html">Vissza az SCP-archívumhoz <span aria-hidden="true">→</span></a>
      </div>
      <dl class="stats">
        <div class="stats__item"><dt>Entitás</dt><dd>{PC_TOTAL:02d}</dd></div>
        <div class="stats__item"><dt>Osztály</dt><dd>{len(PC_CLASSES):02d}</dd></div>
        <div class="stats__item"><dt>Dosszié</dt><dd>{PC_TOTAL:02d}</dd></div>
        <div class="stats__item"><dt>Témakör</dt><dd>10</dd></div>
      </dl>
    </div>
  </section>

  <div class="wrap">
    <div class="feature-strip" aria-label="Az SCP-PC szekció jellemzői">
      <div class="feature">
        <span class="feature__num">01</span>
        <div><strong>Resetek főként</strong><span>Újraindítási hurkok, hideg boot és visszaállítási pontok.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">02</span>
        <div><strong>Szerver és IT</strong><span>Szerver-szellemek, cache-emlékek, firmware és port-resetek.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">03</span>
        <div><strong>Külön azonosítók</strong><span>Az SCP-PC sorozat nem keveredik a numerikus SCP- vagy SCP-DEVIL-kódokkal.</span></div>
      </div>
    </div>
  </div>

  <section class="archive wrap" id="jegyzek" aria-labelledby="pc-jegyzek-cim">
    <div class="section-head">
      <div>
        <p class="eyebrow">01 / SCP-PC JEGYZÉK</p>
        <h2 id="pc-jegyzek-cim">Az összes dosszié</h2>
      </div>
      <p class="section-head__note">Válassz veszélyességi osztályt, vagy keress névre, fogalomra és reset-naplóra. A kártyák teljes felülete kattintható.</p>
    </div>

    <div class="toolbar">
      <div class="searchbox">
        <svg class="searchbox__icon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"></circle><path d="m16 16 4.2 4.2"></path></svg>
        <label class="sr-only" for="pc-search">Keresés az SCP-PC archívumban</label>
        <input id="pc-search" type="search" placeholder="Keresés névre, fogalomra, naplóra…" autocomplete="off" spellcheck="false" data-pc-search>
        <kbd class="searchbox__key" aria-hidden="true">/</kbd>
      </div>
      <div class="chips" role="group" aria-label="Szűrés veszélyességi osztály szerint">
        {"".join(chips)}
      </div>
    </div>

    <div class="results-line">
      <p aria-live="polite"><strong data-pc-count>{PC_TOTAL}</strong> dosszié megjelenítve</p>
      <button class="text-button" type="button" data-pc-reset hidden>Szűrők törlése</button>
    </div>

    <div class="card-grid" data-pc-grid>
      {cards}
    </div>

    <div class="empty-state" data-pc-empty hidden>
      <span class="empty-state__code" aria-hidden="true">0 / {PC_TOTAL:03d}</span>
      <h3>Nincs találat</h3>
      <p>Próbálj másik nevet, fogalmat, naplóbejegyzést vagy veszélyességi osztályt.</p>
      <button class="button button--ghost button--small" type="button" data-pc-reset>Összes dosszié megjelenítése</button>
    </div>

    <p class="franchise-note">{esc(PC_SITE['meta']['disclaimer'])}</p>
  </section>
</main>"""

    return shell(
        title=f"SCP-PC – {PC_TOTAL} dosszié // {SITE['meta']['title']}",
        description=PC_SITE["meta"]["subtitle"],
        prefix="../",
        body=body,
        page_class="page-pc-index",
        active_nav="pc",
        extra_scripts=("pc.js",),
    )


def pc_pager(item: dict) -> str:
    index = PCS.index(item)
    previous = PCS[index - 1] if index > 0 else None
    following = PCS[index + 1] if index < PC_TOTAL - 1 else None

    if previous:
        left = f"""
        <a class="pager__link" href="{previous['slug']}.html">
          <span class="pager__dir">← Előző dosszié</span>
          <span class="pager__id">{esc(previous['code'])}</span>
          <span class="pager__title">{esc(previous['name'])}</span>
        </a>"""
    else:
        left = """
        <a class="pager__link pager__link--archive" href="index.html">
          <span class="pager__dir">← SCP-PC</span>
          <span class="pager__id">Jegyzék</span>
          <span class="pager__title">Vissza az összes dossziéhoz</span>
        </a>"""

    if following:
        right = f"""
        <a class="pager__link pager__link--next" href="{following['slug']}.html">
          <span class="pager__dir">Következő dosszié →</span>
          <span class="pager__id">{esc(following['code'])}</span>
          <span class="pager__title">{esc(following['name'])}</span>
        </a>"""
    else:
        right = """
        <a class="pager__link pager__link--next pager__link--archive" href="index.html">
          <span class="pager__dir">SCP-PC →</span>
          <span class="pager__id">Jegyzék</span>
          <span class="pager__title">Vissza az összes dossziéhoz</span>
        </a>"""

    return f'<nav class="pager" aria-label="Előző és következő SCP-PC">{left}{right}</nav>'


def pc_map(item: dict) -> str:
    groups = []
    for danger_class in PC_CLASSES:
        relatives = [
            pc for pc in PCS if pc["danger_class"] == danger_class
        ]
        links = []
        for pc in relatives:
            if pc["code"] == item["code"]:
                links.append(
                    f'<a class="map__item is-current" href="{pc["slug"]}.html" '
                    f'aria-current="page">{esc(pc["code"])}</a>'
                )
            else:
                links.append(
                    f'<a class="map__item" href="{pc["slug"]}.html" '
                    f'title="{esc(pc["name"])}">{esc(pc["code"])}</a>'
                )
        groups.append(
            f'<div class="map-group">'
            f'<p class="map-group__label">{danger_class.upper()} <span>/ {len(relatives)} DOSSZIÉ</span></p>'
            f'<div class="map-grid">{"".join(links)}</div>'
            f"</div>"
        )

    return f"""
<section class="archive-map wrap" aria-labelledby="pc-terkep-cim">
  <div class="section-head section-head--compact">
    <div>
      <p class="eyebrow">02 / VESZÉLYESSÉGI OSZTÁLYOK</p>
      <h2 id="pc-terkep-cim">Minden SCP-PC</h2>
    </div>
    <p class="section-head__note">Az éppen olvasott dosszié kiemelve látható.</p>
  </div>
  <div class="map-groups">
    {"".join(groups)}
  </div>
</section>"""


def build_pc_detail(item: dict) -> str:
    paragraphs = "".join(
        f"<p>{esc(paragraph)}</p>" for paragraph in item["description"][1:]
    )
    abilities = "".join(
        f"<li>{esc(ability)}</li>" for ability in item["abilities"]
    )
    logs = "".join(f"<li>{esc(line)}</li>" for line in item["logs"])
    related = "".join(
        f'<li><a class="ref-link" href="{PC_BY_CODE[ref]["slug"]}.html">'
        f'<span class="ref-link__id">{esc(ref)}</span>'
        f'<span class="ref-link__title">{esc(PC_BY_CODE[ref]["name"])}</span>'
        f'<span class="ref-link__arrow" aria-hidden="true">→</span></a></li>'
        for ref in item.get("related", [])
        if ref in PC_BY_CODE
    )
    if not related:
        related = '<p class="side-empty">Nincs kapcsolódó dosszié.</p>'

    body = f"""
<main id="tartalom">
  <div class="doc-chrome wrap">
    <nav class="breadcrumb" aria-label="Morzsamenü">
      <a href="../index.html">Archívum</a>
      <span class="breadcrumb__sep" aria-hidden="true">/</span>
      <a href="index.html">SCP-PC</a>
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
      <p class="doc-kicker"><img class="doc-kicker__logo" src="../assets/scp-logo.svg" alt="">SCP-PC<span class="doc-kicker__sep">/</span>IT-ANOMÁLIÁK</p>
      <div class="doc-heading">
        <span class="doc-id">{esc(item['code'])}</span>
        <h1>{esc(item['name'])}</h1>
      </div>
      <dl class="doc-meta">
        <div><dt>Kód</dt><dd>{esc(item['code'])}</dd></div>
        <div><dt>Veszélyességi osztály</dt><dd><span class="danger-pill danger-pill--{item['danger_class'].lower()}">{esc(item['danger_class'])}</span></dd></div>
        <div><dt>Eredet</dt><dd>Számítógépes anomália</dd></div>
        <div><dt>Státusz</dt><dd>{esc(item['status'])}</dd></div>
      </dl>
    </header>

    <div class="doc-layout">
      <div class="doc-layout__main">
        <section class="panel prose" aria-labelledby="pc-dosszie-cim">
          <div class="panel-head">
            <span class="panel-head__num">01</span>
            <h2 id="pc-dosszie-cim">Dosszié</h2>
            <span class="panel-head__rule" aria-hidden="true"></span>
          </div>
          <p class="doc-lead">{esc(item['description'][0])}</p>
          {paragraphs}
          <div class="mtf-subsection">
            <h3>Anomáliák</h3>
            <ul class="doc-list">{abilities}</ul>
          </div>
          <div class="mtf-subsection">
            <h3>Tárolási eljárás</h3>
            <p>{esc(item['containment'])}</p>
          </div>
          <div class="mtf-subsection">
            <h3>Reset-napló / Eseményjegyzőkönyv</h3>
            <ul class="doc-list">{logs}</ul>
          </div>
          <p class="franchise-note">{esc(PC_SITE['meta']['disclaimer'])}</p>
        </section>

        {pc_pager(item)}
      </div>

      <aside class="doc-side" aria-label="Az SCP-PC adatai">
        <section class="panel side-panel">
          <div class="panel-head">
            <span class="panel-head__num">02</span>
            <h2>Adatok</h2>
          </div>
          <dl class="detail-list">
            <div><dt>Kód</dt><dd>{esc(item['code'])}</dd></div>
            <div><dt>Osztály</dt><dd>{esc(item['danger_class'])}</dd></div>
            <div><dt>Státusz</dt><dd>{esc(item['status'])}</dd></div>
            <div><dt>Fogalom</dt><dd>{esc(item['concept'])}</dd></div>
          </dl>
        </section>

        <section class="panel side-panel">
          <div class="panel-head">
            <span class="panel-head__num">03</span>
            <h2>Idézet</h2>
          </div>
          <blockquote class="mtf-motto">„{esc(item['quote'])}”</blockquote>
        </section>

        <section class="panel side-panel">
          <div class="panel-head">
            <span class="panel-head__num">04</span>
            <h2>Kapcsolódó dossziék</h2>
          </div>
          <ul class="ref-list">{related}</ul>
        </section>
      </aside>
    </div>
  </article>

  {pc_map(item)}
</main>"""

    return shell(
        title=f"{item['code']} – {item['name']} // {PC_SITE['meta']['title']}",
        description=f"{item['code']} – {item['name']}. {item['concept']}. {item['role']}",
        prefix="../",
        body=body,
        page_class="page-pc-detail",
        active_nav="pc",
    )


def council_search_blob(item: dict) -> str:
    operations = " ".join(
        f"{operation['title']} {operation['text']}"
        for operation in item.get("operations", [])
    )
    return " ".join(
        [
            item["code"],
            item["name"],
            item["domain"],
            item["mandate"],
            item["role"],
            item["status"],
            item["quote"],
            *[str(value) for value in item.get("responsibilities", [])],
            str(item.get("clearance", "")),
            operations,
        ]
    )


def council_card(item: dict, index: int) -> str:
    return f"""
      <a class="card" href="{item['slug']}.html" data-section-card data-search="{esc(council_search_blob(item))}" aria-label="{esc(item['code'])} – {esc(item['name'])} dosszié megnyitása" style="--i:{index % 12}">
        <span class="card__top">
          <span class="card__id">{esc(item['code'])}</span>
          <span class="card__series">TANÁCS</span>
        </span>
        <h3 class="card__title">{esc(item['name'])}</h3>
        <span class="card__excerpt">{esc(item['domain'])}</span>
        <span class="card__cta">Dosszié megnyitása <span class="card__arrow" aria-hidden="true">→</span></span>
      </a>"""


def build_council_index() -> str:
    cards = "".join(
        council_card(item, index) for index, item in enumerate(COUNCILS)
    )

    body = f"""
<main id="tartalom">
  <section class="hero">
    <div class="wrap hero__inner">
      <p class="kicker"><img class="kicker__logo" src="../assets/scp-logo.svg" alt=""><span class="kicker__line" aria-hidden="true"></span>BELSŐ ARCHÍVUM<span class="kicker__sep">/</span>TANÁCSOK</p>
      <h1 class="hero__title">Öt tanács.<br> <span>Öt hatáskör.</span></h1>
      <p class="hero__lead">{esc(COUNCIL_SITE['meta']['subtitle'])} Nem egyetlen testületről van szó: az O3, O5, O7, O9 és O11 külön tanácsok, saját mandátummal, dossziéval és kapcsolati hálóval.</p>
      <div class="hero__actions">
        <a class="button button--primary" href="#jegyzek">Tanácsok megnyitása <span aria-hidden="true">↓</span></a>
        <a class="button button--ghost" href="../index.html">Vissza az SCP-archívumhoz <span aria-hidden="true">→</span></a>
      </div>
      <dl class="stats">
        <div class="stats__item"><dt>Tanács</dt><dd>{COUNCIL_TOTAL:02d}</dd></div>
        <div class="stats__item"><dt>Hatáskör</dt><dd>{COUNCIL_TOTAL:02d}</dd></div>
        <div class="stats__item"><dt>Dosszié</dt><dd>{COUNCIL_TOTAL:02d}</dd></div>
        <div class="stats__item"><dt>Szint</dt><dd>05</dd></div>
      </dl>
    </div>
  </section>

  <div class="wrap">
    <div class="feature-strip" aria-label="A Tanácsok szekció jellemzői">
      <div class="feature">
        <span class="feature__num">01</span>
        <div><strong>Öt külön testület</strong><span>Az O3, O5, O7, O9 és O11 nem egy tanács tagjai, hanem önálló tanácsok.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">02</span>
        <div><strong>Nem csak O5</strong><span>Minden tanács saját mandátummal és döntési jogkörrel rendelkezik.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">03</span>
        <div><strong>Kereshető dossziék</strong><span>Keresés tanácsra, hatáskörre, műveletre és idézetre is.</span></div>
      </div>
    </div>
  </div>

  <section class="archive wrap" id="jegyzek" aria-labelledby="council-jegyzek-cim">
    <div class="section-head">
      <div>
        <p class="eyebrow">01 / TANÁCSOK JEGYZÉKE</p>
        <h2 id="council-jegyzek-cim">Az összes tanács</h2>
      </div>
      <p class="section-head__note">Válassz tanácsot, vagy keress hatáskörre, műveletre és idézetre. A kártyák teljes felülete kattintható.</p>
    </div>

    <div class="toolbar">
      <div class="searchbox">
        <svg class="searchbox__icon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"></circle><path d="m16 16 4.2 4.2"></path></svg>
        <label class="sr-only" for="council-search">Keresés a Tanácsok archívumában</label>
        <input id="council-search" type="search" placeholder="Keresés tanácsra, hatáskörre, műveletre…" autocomplete="off" spellcheck="false" data-section-search>
        <kbd class="searchbox__key" aria-hidden="true">/</kbd>
      </div>
    </div>

    <div class="results-line">
      <p aria-live="polite"><strong data-section-count>{COUNCIL_TOTAL}</strong> tanács megjelenítve</p>
      <button class="text-button" type="button" data-section-reset hidden>Szűrők törlése</button>
    </div>

    <div class="card-grid" data-section-grid>
      {cards}
    </div>

    <div class="empty-state" data-section-empty hidden>
      <span class="empty-state__code" aria-hidden="true">0 / {COUNCIL_TOTAL:03d}</span>
      <h3>Nincs találat</h3>
      <p>Próbálj másik tanácsot, hatáskört vagy műveleti kifejezést.</p>
      <button class="button button--ghost button--small" type="button" data-section-reset>Összes tanács megjelenítése</button>
    </div>
  </section>
</main>"""

    return shell(
        title=f"Tanácsok – {COUNCIL_TOTAL} külön testület // {SITE['meta']['title']}",
        description=COUNCIL_SITE["meta"]["subtitle"],
        prefix="../",
        body=body,
        page_class="page-council-index",
        active_nav="council",
        extra_scripts=("section.js",),
    )


def council_pager(item: dict) -> str:
    index = COUNCILS.index(item)
    previous = COUNCILS[index - 1] if index > 0 else None
    following = COUNCILS[index + 1] if index < COUNCIL_TOTAL - 1 else None

    if previous:
        left = f"""
        <a class="pager__link" href="{previous['slug']}.html">
          <span class="pager__dir">← Előző tanács</span>
          <span class="pager__id">{esc(previous['code'])}</span>
          <span class="pager__title">{esc(previous['name'])}</span>
        </a>"""
    else:
        left = """
        <a class="pager__link pager__link--archive" href="index.html">
          <span class="pager__dir">← Tanácsok</span>
          <span class="pager__id">Jegyzék</span>
          <span class="pager__title">Vissza az összes tanácshoz</span>
        </a>"""

    if following:
        right = f"""
        <a class="pager__link pager__link--next" href="{following['slug']}.html">
          <span class="pager__dir">Következő tanács →</span>
          <span class="pager__id">{esc(following['code'])}</span>
          <span class="pager__title">{esc(following['name'])}</span>
        </a>"""
    else:
        right = """
        <a class="pager__link pager__link--next pager__link--archive" href="index.html">
          <span class="pager__dir">Tanácsok →</span>
          <span class="pager__id">Jegyzék</span>
          <span class="pager__title">Vissza az összes tanácshoz</span>
        </a>"""

    return f'<nav class="pager" aria-label="Előző és következő tanács">{left}{right}</nav>'


def council_map(item: dict) -> str:
    links = []
    for council in COUNCILS:
        if council["code"] == item["code"]:
            links.append(
                f'<a class="map__item is-current" href="{council["slug"]}.html" '
                f'aria-current="page">{esc(council["code"])}</a>'
            )
        else:
            links.append(
                f'<a class="map__item" href="{council["slug"]}.html" '
                f'title="{esc(council["name"])}">{esc(council["code"])}</a>'
            )

    return f"""
<section class="archive-map wrap" aria-labelledby="council-terkep-cim">
  <div class="section-head section-head--compact">
    <div>
      <p class="eyebrow">02 / TANÁCSOK</p>
      <h2 id="council-terkep-cim">Minden tanács</h2>
    </div>
    <p class="section-head__note">Öt külön testület. Az éppen olvasott tanács kiemelve látható.</p>
  </div>
  <div class="map-groups">
    <div class="map-group">
      <p class="map-group__label">TANÁCSOK <span>/ {COUNCIL_TOTAL} TESTÜLET</span></p>
      <div class="map-grid">{"".join(links)}</div>
    </div>
  </div>
</section>"""


def build_council_detail(item: dict) -> str:
    paragraphs = "".join(
        f"<p>{esc(paragraph)}</p>" for paragraph in item["description"][1:]
    )
    responsibilities = "".join(
        f"<li>{esc(value)}</li>" for value in item["responsibilities"]
    )
    operations = "".join(
        f'<div class="mtf-operation"><h3>{esc(operation["title"])}</h3>'
        f'<p>{esc(operation["text"])}</p></div>'
        for operation in item["operations"]
    )
    section_links = "".join(
        f'<li><a class="ref-link" href="{esc(link["url"])}">'
        f'<span class="ref-link__id">→</span>'
        f'<span class="ref-link__title">{esc(link["label"])}</span>'
        f'<span class="ref-link__arrow" aria-hidden="true">↗</span></a></li>'
        for link in item.get("section_links", [])
    )
    body = f"""
<main id="tartalom">
  <div class="doc-chrome wrap">
    <nav class="breadcrumb" aria-label="Morzsamenü">
      <a href="../index.html">Archívum</a>
      <span class="breadcrumb__sep" aria-hidden="true">/</span>
      <a href="index.html">Tanácsok</a>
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
      <p class="doc-kicker"><img class="doc-kicker__logo" src="../assets/scp-logo.svg" alt="">TANÁCSI DOSSZIÉ<span class="doc-kicker__sep">/</span>{esc(item['domain'].upper())}</p>
      <div class="doc-heading">
        <span class="doc-id">{esc(item['code'])}</span>
        <h1>{esc(item['name'])}</h1>
      </div>
      <dl class="doc-meta">
        <div><dt>Kód</dt><dd>{esc(item['code'])}</dd></div>
        <div><dt>Hatáskör</dt><dd>{esc(item['domain'])}</dd></div>
        <div><dt>Státusz</dt><dd><span class="status-pill">{esc(item['status'])}</span></dd></div>
        <div><dt>Alapítás</dt><dd>{esc(item['founded'])}</dd></div>
      </dl>
    </header>

    <div class="doc-layout">
      <div class="doc-layout__main">
        <section class="panel prose" aria-labelledby="council-dosszie-cim">
          <div class="panel-head">
            <span class="panel-head__num">01</span>
            <h2 id="council-dosszie-cim">Dosszié</h2>
            <span class="panel-head__rule" aria-hidden="true"></span>
          </div>
          <p class="doc-lead">{esc(item['role'])}</p>
          {paragraphs}
          <div class="mtf-subsection">
            <h3>Mandátum</h3>
            <p>{esc(item['mandate'])}</p>
          </div>
          <div class="mtf-subsection">
            <h3>Hatáskörök</h3>
            <ul class="doc-list">{responsibilities}</ul>
          </div>
          <div class="mtf-subsection">
            <h3>Ismert műveletek</h3>
            {operations}
          </div>
        </section>

        {council_pager(item)}
      </div>

      <aside class="doc-side" aria-label="A tanács adatai">
        <section class="panel side-panel">
          <div class="panel-head">
            <span class="panel-head__num">02</span>
            <h2>Adatok</h2>
          </div>
          <dl class="detail-list">
            <div><dt>Kód</dt><dd>{esc(item['code'])}</dd></div>
            <div><dt>Hatáskör</dt><dd>{esc(item['domain'])}</dd></div>
            <div><dt>Státusz</dt><dd>{esc(item['status'])}</dd></div>
            <div><dt>Jogosultság</dt><dd>{esc(item['clearance'])}</dd></div>
            <div><dt>Alapítás</dt><dd>{esc(item['founded'])}</dd></div>
          </dl>
        </section>

        <section class="panel side-panel">
          <div class="panel-head">
            <span class="panel-head__num">03</span>
            <h2>Idézet</h2>
          </div>
          <blockquote class="mtf-motto">„{esc(item['quote'])}”</blockquote>
        </section>

        {f'<section class="panel side-panel"><div class="panel-head"><span class="panel-head__num">04</span><h2>Kapcsolódó szekciók</h2></div><ul class="ref-list">{section_links}</ul></section>' if section_links else ''}
      </aside>
    </div>
  </article>

  {council_map(item)}
</main>"""

    return shell(
        title=f"{item['code']} – {item['name']} // {COUNCIL_SITE['meta']['title']}",
        description=f"{item['code']} – {item['name']}. {item['domain']}. {item['role']}",
        prefix="../",
        body=body,
        page_class="page-council-detail",
        active_nav="council",
    )


def dimension_search_blob(item: dict) -> str:
    return " ".join(
        [
            item["id"],
            item["title"],
            item.get("dimension_class", ""),
            item.get("status", ""),
            item.get("quote", ""),
            item.get("description", ""),
            *[str(bullet) for bullet in item.get("bullets", [])],
        ]
    )


def dimension_card(item: dict, index: int) -> str:
    obj_class = item_class(item)
    return f"""
      <a class="card" href="{item['slug']}.html" data-section-card data-class="{esc(obj_class)}" data-search="{esc(dimension_search_blob(item))}" aria-label="SCP-{esc(item['id'])} – {esc(item['title'])} dokumentum megnyitása" style="--i:{index % 12}">
        <span class="card__top">
          <span class="card__id">SCP-{esc(item['id'])}</span>
          <span class="card__series">{esc(obj_class.upper() if obj_class else 'INTERDIM')}</span>
        </span>
        <h3 class="card__title">{esc(item['title'])}</h3>
        <span class="card__excerpt">{esc(item['description'])}</span>
        <span class="card__cta">Dokumentum megnyitása <span class="card__arrow" aria-hidden="true">→</span></span>
      </a>"""


def build_dimension_index() -> str:
    cards = "".join(
        dimension_card(item, index) for index, item in enumerate(DIMENSION_SCPS)
    )
    class_counts = {
        danger_class: sum(
            1
            for item in DIMENSION_SCPS
            if item_class(item) == danger_class
        )
        for danger_class in DIMENSION_CLASSES
    }
    chips = [
        f'<button class="chip is-active" type="button" data-section-filter="all" aria-pressed="true">Mind <span>{DIMENSION_TOTAL}</span></button>'
    ]
    for danger_class in DIMENSION_CLASSES:
        chips.append(
            f'<button class="chip" type="button" data-section-filter="{danger_class}" aria-pressed="false">{danger_class.upper()} <span>{class_counts[danger_class]}</span></button>'
        )
    dimension_classes = len(
        {item.get("dimension_class", "") for item in DIMENSION_SCPS}
    )

    body = f"""
<main id="tartalom">
  <section class="hero">
    <div class="wrap hero__inner">
      <p class="kicker"><img class="kicker__logo" src="../assets/scp-logo.svg" alt=""><span class="kicker__line" aria-hidden="true"></span>BELSŐ ARCHÍVUM<span class="kicker__sep">/</span>INTERDIMENSIONÁLIS</p>
      <h1 class="hero__title">A dimenziók<br> <span>határán.</span></h1>
      <p class="hero__lead">{esc(DIMENSION_SITE['meta']['subtitle'])} Az SCP-1001–1010 és SCP-3011–3100 külön szekciót alkotnak: nem részei a fő 3000-es archívumnak, de ugyanolyan SCP-stílusú dossziékkal rendelkeznek. A szekciót az <a class="meta-link" href="../council/o9.html">O9 Tanács</a> felügyeli.</p>
      <div class="hero__actions">
        <a class="button button--primary" href="#jegyzek">Dossziék megnyitása <span aria-hidden="true">↓</span></a>
        <a class="button button--ghost" href="../council/index.html">Tanácsok <span aria-hidden="true">→</span></a>
      </div>
      <dl class="stats">
        <div class="stats__item"><dt>Entitás</dt><dd>{DIMENSION_TOTAL:02d}</dd></div>
        <div class="stats__item"><dt>Dimenziótípus</dt><dd>{dimension_classes:02d}</dd></div>
        <div class="stats__item"><dt>Dosszié</dt><dd>{DIMENSION_TOTAL:02d}</dd></div>
        <div class="stats__item"><dt>Felügyelet</dt><dd>O9</dd></div>
      </dl>
    </div>
  </section>

  <div class="wrap">
    <div class="feature-strip" aria-label="Az Interdimensionális szekció jellemzői">
      <div class="feature">
        <span class="feature__num">01</span>
        <div><strong>Külön szekció</strong><span>Az SCP-1001–1010 és SCP-3011–3100 nem keveredik a fő 3000-es SCP-listába.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">02</span>
        <div><strong>Dimenziók határa</strong><span>{dimension_classes} féle dimenziótípus, a tükörsíktól a kristálytérig.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">03</span>
        <div><strong>O9 felügyelet</strong><span>A tanács pecsétje nélkül egyetlen határátlépés sem engedélyezett.</span></div>
      </div>
    </div>
  </div>

  <section class="archive wrap" id="jegyzek" aria-labelledby="dimension-jegyzek-cim">
    <div class="section-head">
      <div>
        <p class="eyebrow">01 / INTERDIMENSIONÁLIS JEGYZÉK</p>
        <h2 id="dimension-jegyzek-cim">Az összes entitás</h2>
      </div>
      <p class="section-head__note">Válassz objektumosztályt, vagy keress névre, dimenziótípusra és jelenségre. A kártyák teljes felülete kattintható.</p>
    </div>

    <div class="toolbar">
      <div class="searchbox">
        <svg class="searchbox__icon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"></circle><path d="m16 16 4.2 4.2"></path></svg>
        <label class="sr-only" for="dimension-search">Keresés az interdimenziós archívumban</label>
        <input id="dimension-search" type="search" placeholder="Keresés névre, dimenziótípusra, jelenségre…" autocomplete="off" spellcheck="false" data-section-search>
        <kbd class="searchbox__key" aria-hidden="true">/</kbd>
      </div>
      <div class="chips" role="group" aria-label="Szűrés objektumosztály szerint">
        {"".join(chips)}
      </div>
    </div>

    <div class="results-line">
      <p aria-live="polite"><strong data-section-count>{DIMENSION_TOTAL}</strong> entitás megjelenítve</p>
      <button class="text-button" type="button" data-section-reset hidden>Szűrők törlése</button>
    </div>

    <div class="card-grid" data-section-grid>
      {cards}
    </div>

    <div class="empty-state" data-section-empty hidden>
      <span class="empty-state__code" aria-hidden="true">0 / {DIMENSION_TOTAL:03d}</span>
      <h3>Nincs találat</h3>
      <p>Próbálj másik nevet, dimenziótípust, jelenséget vagy objektumosztályt.</p>
      <button class="button button--ghost button--small" type="button" data-section-reset>Összes entitás megjelenítése</button>
    </div>

    <p class="franchise-note">{esc(DIMENSION_SITE['meta']['disclaimer'])}</p>
  </section>
</main>"""

    return shell(
        title=f"Interdimensionális SCP-k – {DIMENSION_TOTAL} entitás // {SITE['meta']['title']}",
        description=DIMENSION_SITE["meta"]["subtitle"],
        prefix="../",
        body=body,
        page_class="page-dimension-index",
        active_nav="dimension",
        extra_scripts=("section.js",),
    )


def dimension_pager(item: dict) -> str:
    index = DIMENSION_SCPS.index(item)
    previous = DIMENSION_SCPS[index - 1] if index > 0 else None
    following = (
        DIMENSION_SCPS[index + 1] if index < DIMENSION_TOTAL - 1 else None
    )

    if previous:
        left = f"""
        <a class="pager__link" href="{previous['slug']}.html">
          <span class="pager__dir">← Előző entitás</span>
          <span class="pager__id">SCP-{esc(previous['id'])}</span>
          <span class="pager__title">{esc(previous['title'])}</span>
        </a>"""
    else:
        left = """
        <a class="pager__link pager__link--archive" href="index.html">
          <span class="pager__dir">← Interdimensionális</span>
          <span class="pager__id">Jegyzék</span>
          <span class="pager__title">Vissza az összes entitáshoz</span>
        </a>"""

    if following:
        right = f"""
        <a class="pager__link pager__link--next" href="{following['slug']}.html">
          <span class="pager__dir">Következő entitás →</span>
          <span class="pager__id">SCP-{esc(following['id'])}</span>
          <span class="pager__title">{esc(following['title'])}</span>
        </a>"""
    else:
        right = """
        <a class="pager__link pager__link--next pager__link--archive" href="index.html">
          <span class="pager__dir">Interdimensionális →</span>
          <span class="pager__id">Jegyzék</span>
          <span class="pager__title">Vissza az összes entitáshoz</span>
        </a>"""

    return f'<nav class="pager" aria-label="Előző és következő interdimenziós entitás">{left}{right}</nav>'


def dimension_map(item: dict) -> str:
    groups = []
    for danger_class in DIMENSION_CLASSES:
        relatives = [
            entry for entry in DIMENSION_SCPS if item_class(entry) == danger_class
        ]
        if not relatives:
            continue
        links = []
        for entry in relatives:
            if entry["id"] == item["id"]:
                links.append(
                    f'<a class="map__item is-current" href="{entry["slug"]}.html" '
                    f'aria-current="page">SCP-{esc(entry["id"])}</a>'
                )
            else:
                links.append(
                    f'<a class="map__item" href="{entry["slug"]}.html" '
                    f'title="SCP-{esc(entry["id"])} – {esc(entry["title"])}">SCP-{esc(entry["id"])}</a>'
                )
        groups.append(
            f'<div class="map-group">'
            f'<p class="map-group__label">{danger_class.upper()} <span>/ {len(relatives)} ENTITÁS</span></p>'
            f'<div class="map-grid">{"".join(links)}</div>'
            f"</div>"
        )

    return f"""
<section class="archive-map wrap" aria-labelledby="dimension-terkep-cim">
  <div class="section-head section-head--compact">
    <div>
      <p class="eyebrow">02 / OBJEKTUMOSZTÁLYOK</p>
      <h2 id="dimension-terkep-cim">Minden interdimenziós entitás</h2>
    </div>
    <p class="section-head__note">Az éppen olvasott entitás kiemelve látható. A szekciót az O9 Tanács felügyeli.</p>
  </div>
  <div class="map-groups">
    {"".join(groups)}
  </div>
</section>"""


def build_dimension_detail(item: dict) -> str:
    obj_class = item_class(item)
    related = "".join(
        f'<li><a class="ref-link" href="scp-{esc(ref)}.html">'
        f'<span class="ref-link__id">SCP-{esc(ref)}</span>'
        f'<span class="ref-link__title">{esc(DIMENSION_BY_ID[ref]["title"])}</span>'
        f'<span class="ref-link__arrow" aria-hidden="true">→</span></a></li>'
        for ref in item.get("related", [])
        if ref in DIMENSION_BY_ID
    )
    body = f"""
<main id="tartalom">
  <div class="doc-chrome wrap">
    <nav class="breadcrumb" aria-label="Morzsamenü">
      <a href="../index.html">Archívum</a>
      <span class="breadcrumb__sep" aria-hidden="true">/</span>
      <a href="index.html">Interdimensionális</a>
      <span class="breadcrumb__sep" aria-hidden="true">/</span>
      <a href="{item['slug']}.html" aria-current="page">SCP-{esc(item['id'])}</a>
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
      <p class="doc-kicker"><img class="doc-kicker__logo" src="../assets/scp-logo.svg" alt="">INTERDIMENSIONÁLIS<span class="doc-kicker__sep">/</span>SCP-{esc(item['id'])}</p>
      <div class="doc-heading">
        <span class="doc-id">SCP-{esc(item['id'])}</span>
        <h1>{esc(item['title'])}</h1>
      </div>
      <dl class="doc-meta">
        <div><dt>Azonosító</dt><dd>SCP-{esc(item['id'])}</dd></div>
        <div><dt>Objektumosztály</dt><dd><span class="danger-pill danger-pill--{obj_class.lower()}">{esc(obj_class)}</span></dd></div>
        <div><dt>Dimenziótípus</dt><dd>{esc(item.get('dimension_class', '–'))}</dd></div>
        <div><dt>Státusz</dt><dd><span class="status-pill">{esc(item.get('status', '–'))}</span></dd></div>
      </dl>
    </header>

    <div class="doc-layout">
      <div class="doc-layout__main">
        <section class="panel prose" aria-labelledby="dimension-dosszie-cim">
          <div class="panel-head">
            <span class="panel-head__num">01</span>
            <h2 id="dimension-dosszie-cim">Dokumentáció</h2>
            <span class="panel-head__rule" aria-hidden="true"></span>
          </div>
          <p class="section-badge">INTERDIMENSIONÁLIS SCP</p>
          {render_body(item, "../")}
          <p class="link-note">
            <span class="link-note__mark" aria-hidden="true">↗</span>
            Ez az entitás a külön Interdimensionális szekció része, nem a fő 3000-es SCP-archívumé. A szövegben szereplő SCP-azonosítók a megfelelő dossziéra mutatnak.
          </p>
        </section>

        {dimension_pager(item)}
      </div>

      <aside class="doc-side" aria-label="Az interdimenziós entitás adatai">
        <section class="panel side-panel">
          <div class="panel-head">
            <span class="panel-head__num">02</span>
            <h2>Adatok</h2>
          </div>
          <dl class="detail-list">
            <div><dt>Azonosító</dt><dd>SCP-{esc(item['id'])}</dd></div>
            <div><dt>Osztály</dt><dd>{esc(obj_class)}</dd></div>
            <div><dt>Dimenziótípus</dt><dd>{esc(item.get('dimension_class', '–'))}</dd></div>
            <div><dt>Státusz</dt><dd>{esc(item.get('status', '–'))}</dd></div>
            <div><dt>Felügyelet</dt><dd><a class="meta-link" href="../council/o9.html">O9 Tanács</a></dd></div>
          </dl>
        </section>

        <section class="panel side-panel">
          <div class="panel-head">
            <span class="panel-head__num">03</span>
            <h2>Kapcsolódó entitások</h2>
          </div>
          {f'<ul class="ref-list">{related}</ul>' if related else '<p class="side-empty">Nincs megadott kapcsolódó entitás.</p>'}
        </section>

        <section class="panel side-panel">
          <div class="panel-head">
            <span class="panel-head__num">04</span>
            <h2>Idézet</h2>
          </div>
          <blockquote class="mtf-motto">„{esc(item.get('quote', ''))}”</blockquote>
        </section>
      </aside>
    </div>
  </article>

  {dimension_map(item)}
</main>"""

    return shell(
        title=f"SCP-{item['id']} – {item['title']} // {DIMENSION_SITE['meta']['title']}",
        description=f"SCP-{item['id']} – {item['title']}. {item.get('dimension_class', '')}. {item['description']}",
        prefix="../",
        body=body,
        page_class="page-dimension-detail",
        active_nav="dimension",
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
            if sid == current_id:
                attr = ' class="map__item is-current" aria-current="page"'
            else:
                attr = ' class="map__item"'
            links.append(
                f'<a{attr} href="../scp/scp-{sid}.html">SCP-{sid}</a>'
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
      <p class="doc-kicker"><img class="doc-kicker__logo" src="../assets/scp-logo.svg" alt="">ENTITÁSDOKUMENTUM<span class="doc-kicker__sep">/</span>{series['upper']}{class_kicker}</p>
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
    if len(DEVILS) != len({item["code"] for item in DEVILS}):
        raise SystemExit("Hiba: ismétlődő SCP-DEVIL-kód a data/devils.json fájlban.")
    if len(DEVILS) != len({item["slug"] for item in DEVILS}):
        raise SystemExit("Hiba: ismétlődő SCP-DEVIL-slug a data/devils.json fájlban.")
    devil_codes = {item["code"] for item in DEVILS}
    for item in DEVILS:
        for ref in item.get("related", []):
            if ref not in devil_codes or ref == item["code"]:
                raise SystemExit(
                    f"Hiba: érvénytelen SCP-DEVIL-hivatkozás: {item['code']} -> {ref}."
                )
    if len(PCS) != len({item["code"] for item in PCS}):
        raise SystemExit("Hiba: ismétlődő SCP-PC-kód a data/pcs.json fájlban.")
    if len(PCS) != len({item["slug"] for item in PCS}):
        raise SystemExit("Hiba: ismétlődő SCP-PC-slug a data/pcs.json fájlban.")
    pc_codes = {item["code"] for item in PCS}
    if pc_codes & devil_codes:
        raise SystemExit("Hiba: az SCP-PC és SCP-DEVIL kódok átfednek.")
    for item in PCS:
        for ref in item.get("related", []):
            if ref not in pc_codes or ref == item["code"]:
                raise SystemExit(
                    f"Hiba: érvénytelen SCP-PC-hivatkozás: {item['code']} -> {ref}."
                )
    if len(COUNCILS) != len({item["code"] for item in COUNCILS}):
        raise SystemExit("Hiba: ismétlődő tanácskód a data/councils.json fájlban.")
    if len(COUNCILS) != len({item["slug"] for item in COUNCILS}):
        raise SystemExit("Hiba: ismétlődő tanács-slug a data/councils.json fájlban.")
    if len(DIMENSION_SCPS) != len({item["id"] for item in DIMENSION_SCPS}):
        raise SystemExit(
            "Hiba: ismétlődő azonosító a data/interdimensional.json fájlban."
        )
    if set(DIMENSION_BY_ID) & set(BY_ID):
        raise SystemExit(
            "Hiba: az interdimenziós azonosítók nem egyezhetnek a fő archívummal."
        )

    out_dir = ROOT / "scp"
    out_dir.mkdir(exist_ok=True)
    for old in out_dir.glob("scp-*.html"):
        old.unlink()

    mtf_dir = ROOT / "mtf"
    mtf_dir.mkdir(exist_ok=True)
    for old in mtf_dir.glob("*.html"):
        old.unlink()

    devil_dir = ROOT / "devil"
    devil_dir.mkdir(exist_ok=True)
    for old in devil_dir.glob("*.html"):
        old.unlink()

    pc_dir = ROOT / "pc"
    pc_dir.mkdir(exist_ok=True)
    for old in pc_dir.glob("*.html"):
        old.unlink()

    council_dir = ROOT / "council"
    council_dir.mkdir(exist_ok=True)
    for old in council_dir.glob("*.html"):
        old.unlink()

    dimension_dir = ROOT / "dimension"
    dimension_dir.mkdir(exist_ok=True)
    for old in dimension_dir.glob("*.html"):
        old.unlink()

    (ROOT / "index.html").write_text(build_index(), encoding="utf-8")
    (ROOT / "404.html").write_text(build_404(), encoding="utf-8")
    (mtf_dir / "index.html").write_text(build_mtf_index(), encoding="utf-8")
    (devil_dir / "index.html").write_text(build_devil_index(), encoding="utf-8")
    (pc_dir / "index.html").write_text(build_pc_index(), encoding="utf-8")
    (council_dir / "index.html").write_text(
        build_council_index(), encoding="utf-8"
    )
    (dimension_dir / "index.html").write_text(
        build_dimension_index(), encoding="utf-8"
    )

    for item in SCPS:
        (out_dir / f"scp-{item['id']}.html").write_text(
            build_detail(item), encoding="utf-8"
        )
    for item in MTFS:
        (mtf_dir / f"{item['slug']}.html").write_text(
            build_mtf_detail(item), encoding="utf-8"
        )
    for item in DEVILS:
        (devil_dir / f"{item['slug']}.html").write_text(
            build_devil_detail(item), encoding="utf-8"
        )
    for item in PCS:
        (pc_dir / f"{item['slug']}.html").write_text(
            build_pc_detail(item), encoding="utf-8"
        )
    for item in COUNCILS:
        (council_dir / f"{item['slug']}.html").write_text(
            build_council_detail(item), encoding="utf-8"
        )
    for item in DIMENSION_SCPS:
        (dimension_dir / f"{item['slug']}.html").write_text(
            build_dimension_detail(item), encoding="utf-8"
        )

    print(
        f"Kész: 1 index, 1 404, {TOTAL} dokumentumoldal, "
        f"1 MTF-index és {MTF_TOTAL} MTF-dosszié, "
        f"1 SCP-DEVIL-index és {DEVIL_TOTAL} SCP-DEVIL-dosszié, "
        f"1 SCP-PC-index és {PC_TOTAL} SCP-PC-dosszié, "
        f"1 tanácsindex és {COUNCIL_TOTAL} tanácsdosszié, "
        f"1 interdimenziós index és {DIMENSION_TOTAL} interdimenziós dosszié."
    )
    print(f"Kimenő egyedi hivatkozások: {TOTAL_LINKS}")
    print(f"Könyvtár: {ROOT}")


if __name__ == "__main__":
    main()
