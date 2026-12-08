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
from collections import Counter
from pathlib import Path

from world_map import MAP_HEIGHT, MAP_SEED, MAP_WIDTH, REGIONS, build_svg, marker_position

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
DEVIL_FULL = DEVILS[:2000]
DEVIL_FULL_TOTAL = len(DEVIL_FULL)
DEVIL_SIMPLE = DEVILS[2000:]
DEVIL_SIMPLE_TOTAL = len(DEVIL_SIMPLE)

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

ITEM_FILE = ROOT / "data" / "items.json"
ITEM_SITE = json.loads(ITEM_FILE.read_text(encoding="utf-8"))
ITEMS = ITEM_SITE["items"]
ITEM_BY_CODE = {item["code"]: item for item in ITEMS}
ITEM_TOTAL = len(ITEMS)
ITEM_CLASSES = ("Safe", "Euclid", "Keter")
ITEM_FULL = ITEMS[:100]
ITEM_FULL_TOTAL = len(ITEM_FULL)
ITEM_SIMPLE = ITEMS[100:]
ITEM_SIMPLE_TOTAL = len(ITEM_SIMPLE)

GATES_FILE = ROOT / "data" / "gates.json"
GATES_SITE = json.loads(GATES_FILE.read_text(encoding="utf-8"))
GATES = GATES_SITE["gates"]
GATES_BY_CODE = {item["code"]: item for item in GATES}
GATES_TOTAL = len(GATES)
GATES_CLASSES = ("Safe", "Euclid", "Keter")

ANOMALY_FILE = ROOT / "data" / "anomalies.json"
ANOMALY_SITE = json.loads(ANOMALY_FILE.read_text(encoding="utf-8"))
ANOMALIES = ANOMALY_SITE["anomalies"]
ANOMALY_BY_CODE = {item["code"]: item for item in ANOMALIES}
ANOMALY_TOTAL = len(ANOMALIES)
ANOMALY_CLASSES = ("Safe", "Euclid", "Keter")

INTERDIMIDRI_FILE = ROOT / "data" / "interdimidri.json"
INTERDIMIDRI_SITE = json.loads(INTERDIMIDRI_FILE.read_text(encoding="utf-8"))
INTERDIMIDRI = INTERDIMIDRI_SITE["interdimidri"]
INTERDIMIDRI_BY_CODE = {item["code"]: item for item in INTERDIMIDRI}
INTERDIMIDRI_TOTAL = len(INTERDIMIDRI)
INTERDIMIDRI_CLASSES = ("Safe", "Euclid", "Keter")
INTERDIMIDRI_SAMPLE = "-_-___ >;* >*;"
INTERDIMIDRI_ALPHABET = "-_>;*<:!?~^=+|/\\"

INTERDIMIDRI_MAP_FILE = ROOT / "data" / "interdimidri_map.json"
INTERDIMIDRI_MAP = json.loads(INTERDIMIDRI_MAP_FILE.read_text(encoding="utf-8"))
INTERDIMIDRI_MAP_NODES = INTERDIMIDRI_MAP["nodes"]
INTERDIMIDRI_MAP_EDGES = INTERDIMIDRI_MAP["edges"]

GU_FILE = ROOT / "data" / "gu.json"
GU_SITE = json.loads(GU_FILE.read_text(encoding="utf-8"))
GUS = GU_SITE["gus"]
GU_BY_CODE = {item["code"]: item for item in GUS}
GU_TOTAL = len(GUS)
GU_CLASSES = ("Safe", "Euclid", "Keter")

GHOUL_FILE = ROOT / "data" / "ghouls.json"
GHOUL_SITE = json.loads(GHOUL_FILE.read_text(encoding="utf-8"))
GHOULS = GHOUL_SITE["ghouls"]
GHOUL_BY_CODE = {item["code"]: item for item in GHOULS}
GHOUL_TOTAL = len(GHOULS)
GHOUL_CLASSES = ("Safe", "Euclid", "Keter")

SINS_FILE = ROOT / "data" / "sins.json"
SINS_SITE = json.loads(SINS_FILE.read_text(encoding="utf-8"))
SINS = SINS_SITE["sins"]
SINS_BY_CODE = {item["code"]: item for item in SINS}
SINS_TOTAL = len(SINS)
SINS_CLASSES = ("Safe", "Euclid", "Keter")

SHADOW_FILE = ROOT / "data" / "shadow.json"
SHADOW_SITE = json.loads(SHADOW_FILE.read_text(encoding="utf-8"))
SHADOWS = SHADOW_SITE["shadow"]
SHADOW_BY_CODE = {item["code"]: item for item in SHADOWS}
SHADOW_TOTAL = len(SHADOWS)
SHADOW_CLASSES = ("Safe", "Euclid", "Keter")

LIBRARY_FILE = ROOT / "data" / "illuminatus.json"
LIBRARY_SITE = json.loads(LIBRARY_FILE.read_text(encoding="utf-8"))
BOOKS = LIBRARY_SITE["books"]
LIBRARY_TOTAL = len(BOOKS)
LIBRARY_CATEGORIES = tuple(dict.fromkeys(book["category"] for book in BOOKS))

LEVELS_FILE = ROOT / "data" / "levels.json"
LEVELS_SITE = json.loads(LEVELS_FILE.read_text(encoding="utf-8"))
LEVELS = LEVELS_SITE["levels"]
LEVELS_TOTAL = len(LEVELS)

SIMPLE_FILE = ROOT / "data" / "simple_scps.json"
SIMPLE_SITE = json.loads(SIMPLE_FILE.read_text(encoding="utf-8"))
SIMPLE_SCPS = SIMPLE_SITE["scps"]
SIMPLE_TOTAL = len(SIMPLE_SCPS)
SIMPLE_CLASSES = ("Safe", "Euclid", "Keter", "Thaumiel", "Apollyon")

SECTION_CONFIGS = {
    "gates": {
        "entries": GATES,
        "by_code": GATES_BY_CODE,
        "total": GATES_TOTAL,
        "classes": GATES_CLASSES,
        "site": GATES_SITE,
        "label": "SCP-GATES",
        "nav": "gates",
        "dir": "gates",
        "script": "gates.js",
        "title": "SCP-GATES – 100 kapu és átjáró",
        "hero_title": "A kapuk<br> <span>archívuma.</span>",
        "hero_lead": "Kapuk, átjárók, ajtók, hidak és peronok SCP-stílusú, kiszámítható dossziékban.",
        "feature1": ("Kapuk és átjárók", "Minden dosszié egy-egy kaput, átjárót vagy határpontot ír le."),
        "feature2": ("Kapu + célpont + aktiválás", "Kaputípus, hova vezet, aktiválás, eredet és idézet."),
        "feature3": ("Külön azonosítók", "Az SCP-GATES sorozat nem keveredik a numerikus SCP-, SCP-DEVIL-, SCP-PC- vagy SCP-ITEM-kódokkal."),
        "stats4_label": "Kaputípus",
        "stats4_value": "10",
        "eyebrow": "01 / SCP-GATES JEGYZÉK",
        "section_title": "Az összes kapu",
        "section_note": "Válassz veszélyességi osztályt, vagy keress névre, kaputípusra és célpontra. A kártyák teljes felülete kattintható.",
        "search_label": "Keresés az SCP-GATES archívumban",
        "search_placeholder": "Keresés névre, kaputípusra, célpontra…",
        "result_word": "kapu",
        "empty_word": "kaput",
        "empty_hint": "Próbálj másik nevet, kaputípust, célpontot vagy veszélyességi osztályt.",
        "doc_kicker": "SCP-GATES / KAPUK ÉS ÁTJÁRÓK",
        "doc_meta_category": "Kaputípus",
        "effect_title": "Hova vezet / hatás",
        "usage_title": "Aktiválás / használat",
        "notes_title": "Származás és megjegyzések",
        "side_aria": "Az SCP-GATES adatai",
        "related_title": "Kapcsolódó kapuk",
        "map_title": "Minden SCP-GATES",
        "map_note": "Az éppen olvasott kapu kiemelve látható.",
        "pager_prev": "Előző kapu",
        "pager_next": "Következő kapu",
        "pager_archive": "Vissza az összes kapuhoz",
        "page_index": "page-gates-index",
        "page_detail": "page-gates-detail",
    },
    "anomaly": {
        "entries": ANOMALIES,
        "by_code": ANOMALY_BY_CODE,
        "total": ANOMALY_TOTAL,
        "classes": ANOMALY_CLASSES,
        "site": ANOMALY_SITE,
        "label": "SCP-ANOMALY",
        "nav": "anomaly",
        "dir": "anomaly",
        "script": "anomaly.js",
        "title": "SCP-ANOMALY – 100 vegyes anomália",
        "hero_title": "A jelenségek<br> <span>archívuma.</span>",
        "hero_lead": "Fény, hang, idő, tér, emlék és további vegyes, klasszikus SCP-stílusú, dokumentált jelenségek.",
        "feature1": ("Vegyes anomáliák", "100 különféle, károkozás nélkül megfigyelt jelenség."),
        "feature2": ("Jelenség + hatás + megfigyelés", "Kategória, hatás, mérési útmutató, eredet és idézet."),
        "feature3": ("Külön azonosítók", "Az SCP-ANOMALY sorozat nem keveredik a numerikus SCP-, SCP-DEVIL-, SCP-PC-, SCP-ITEM- vagy SCP-GATES-kódokkal."),
        "stats4_label": "Jelenségtípus",
        "stats4_value": "10",
        "eyebrow": "01 / SCP-ANOMALY JEGYZÉK",
        "section_title": "Az összes anomália",
        "section_note": "Válassz veszélyességi osztályt, vagy keress névre, kategóriára és hatásra. A kártyák teljes felülete kattintható.",
        "search_label": "Keresés az SCP-ANOMALY archívumban",
        "search_placeholder": "Keresés névre, kategóriára, hatásra…",
        "result_word": "anomália",
        "empty_word": "anomáliát",
        "empty_hint": "Próbálj másik nevet, kategóriát, hatást vagy veszélyességi osztályt.",
        "doc_kicker": "SCP-ANOMALY / VEGYES JELENSÉGEK",
        "doc_meta_category": "Kategória",
        "effect_title": "Anomália hatása",
        "usage_title": "Megfigyelés / kezelés",
        "notes_title": "Származás és megjegyzések",
        "side_aria": "Az SCP-ANOMALY adatai",
        "related_title": "Kapcsolódó anomáliák",
        "map_title": "Minden SCP-ANOMALY",
        "map_note": "Az éppen olvasott anomália kiemelve látható.",
        "pager_prev": "Előző anomália",
        "pager_next": "Következő anomália",
        "pager_archive": "Vissza az összes anomáliához",
        "page_index": "page-anomaly-index",
        "page_detail": "page-anomaly-detail",
    },
    "interdimidri": {
        "entries": INTERDIMIDRI,
        "by_code": INTERDIMIDRI_BY_CODE,
        "total": INTERDIMIDRI_TOTAL,
        "classes": INTERDIMIDRI_CLASSES,
        "site": INTERDIMIDRI_SITE,
        "label": "SCP-INTERDIMIDRI",
        "nav": "interdimidri",
        "dir": "interdimidri",
        "script": "interdimidri.js",
        "title": "SCP-INTERDIMIDRI – A dimenziók fölötti glyph-archívum",
        "hero_title": "A dimenziók<br> <span>fölött.</span>",
        "hero_lead": "100 fölérendelt meta-dosszié, amelyek véletlenszerűen generált glyph-sorokon szólalnak meg; minden jelhez magyar fordítás tartozik.",
        "feature1": ("Fölérendelt réteg", "Az Interdimensionális szekció fölött álló, csendes meta-dossziék."),
        "feature2": ("Glyph-nyelv", "Véletlen jelek, mint a -_-___ >;* >*; – nem kiejtendők, csak rögzítendők."),
        "feature3": ("Külön azonosítók", "Az SCP-INTERDIMIDRI sorozat nem keveredik a numerikus SCP- vagy más külön szekciókkal."),
        "stats4_label": "Felső téma",
        "stats4_value": "10",
        "eyebrow": "01 / SCP-INTERDIMIDRI JEGYZÉK",
        "section_title": "Az összes fölérendelt dosszié",
        "section_note": "Válassz veszélyességi osztályt, vagy keress névre, kategóriára és glyph-sorra. A kártyák teljes felülete kattintható.",
        "search_label": "Keresés az SCP-INTERDIMIDRI archívumban",
        "search_placeholder": "Keresés névre, kategóriára, glyph-re…",
        "result_word": "meta-dosszié",
        "empty_word": "meta-dossziét",
        "empty_hint": "Próbálj másik nevet, kategóriát, glyph-sort vagy veszélyességi osztályt.",
        "doc_kicker": "SCP-INTERDIMIDRI / FÖLÉRENDELT GLYPH-ARCHÍVUM",
        "doc_meta_category": "Felső kategória",
        "effect_title": "Fölérendelt hatás",
        "usage_title": "Megfigyelés / rögzítés",
        "notes_title": "Származás és glyph-megjegyzések",
        "side_aria": "Az SCP-INTERDIMIDRI adatai",
        "related_title": "Kapcsolódó felső dossziék",
        "map_title": "Minden SCP-INTERDIMIDRI",
        "map_note": "Az éppen olvasott fölérendelt dosszié kiemelve látható.",
        "pager_prev": "Előző felső dosszié",
        "pager_next": "Következő felső dosszié",
        "pager_archive": "Vissza az összes felső dossziéhoz",
        "page_index": "page-interdimidri-index",
        "page_detail": "page-interdimidri-detail",
        "card_excerpt": "utterance",
        "show_utterance": True,
        "glyph_sample": INTERDIMIDRI_SAMPLE,
        "glyph_alphabet": INTERDIMIDRI_ALPHABET,
        "glyph_note": "A jeleket nem kell kiejteni. Minden glyph-sorhoz tartozik egy magyar fordítás, amely a dossziéban olvasható.",
        "map_button": True,
    },
    "gu": {
        "entries": GUS,
        "by_code": GU_BY_CODE,
        "total": GU_TOTAL,
        "classes": GU_CLASSES,
        "site": GU_SITE,
        "label": "SCP-GU",
        "nav": "gu",
        "dir": "gu",
        "script": "gu.js",
        "title": "SCP-GU – A Gu világ",
        "hero_title": "A Gu világ<br> <span>archívuma.</span>",
        "hero_lead": "265 Gu a Reverend Insanity ihlette interdimenziós világból, saját SCP-stílusú dossziékkal.",
        "feature1": ("Gu-lista", "265 egyedi Gu a wiki listájából, saját, nem hivatalos értelmezésben."),
        "feature2": ("Rank + path", "Minden dosszié mutatja a Gu rankját, pathját és fejezetét."),
        "feature3": ("Külön azonosítók", "Az SCP-GU sorozat nem keveredik a numerikus SCP- vagy más külön szekciókkal."),
        "stats4_label": "Gu",
        "stats4_value": "265",
        "eyebrow": "01 / SCP-GU JEGYZÉK",
        "section_title": "Az összes Gu",
        "section_note": "Válassz veszélyességi osztályt, vagy keress Gu-névre, pathra és rankra. A kártyák teljes felülete kattintható.",
        "search_label": "Keresés az SCP-GU archívumban",
        "search_placeholder": "Keresés Gu-névre, pathra, rankra…",
        "result_word": "Gu",
        "empty_word": "Gut",
        "empty_hint": "Próbálj másik Gu-nevet, pathot, rankot vagy veszélyességi osztályt.",
        "doc_kicker": "SCP-GU / A GU VILÁG",
        "doc_meta_category": "Path",
        "effect_title": "Gu-hatás",
        "usage_title": "Használat / finomítás",
        "notes_title": "Rank, eredet és megjegyzések",
        "side_aria": "Az SCP-GU adatai",
        "related_title": "Kapcsolódó Gu-k",
        "map_title": "Minden SCP-GU",
        "map_note": "Az éppen olvasott Gu kiemelve látható.",
        "pager_prev": "Előző Gu",
        "pager_next": "Következő Gu",
        "pager_archive": "Vissza az összes Gu-hoz",
        "page_index": "page-gu-index",
        "page_detail": "page-gu-detail",
    },
    "ghoul": {
        "entries": GHOULS,
        "by_code": GHOUL_BY_CODE,
        "total": GHOUL_TOTAL,
        "classes": GHOUL_CLASSES,
        "site": GHOUL_SITE,
        "label": "SCP-GHOUL",
        "nav": "ghoul",
        "dir": "ghoul",
        "script": "ghoul.js",
        "title": "SCP-GHOUL – Tokyo Ghoul világ",
        "hero_title": "A ghoulok<br> <span>archívuma.</span>",
        "hero_lead": "100 ghoul, kagune, RC-típus és CCG-anomália SCP-stílusú, saját dossziékban.",
        "feature1": ("Kagune-típusok", "Ukaku, Koukaku, Rinkaku, Bikaku és a különleges állapotok."),
        "feature2": ("RC + CCG", "Minden dosszié mutatja az RC-típust, a kagunét és a CCG-besorolást."),
        "feature3": ("Külön azonosítók", "Az SCP-GHOUL sorozat nem keveredik a többi szekcióval."),
        "stats4_label": "Dosszié",
        "stats4_value": "100",
        "eyebrow": "01 / SCP-GHOUL JEGYZÉK",
        "section_title": "Az összes ghoul-anomália",
        "section_note": "Válassz veszélyességi osztályt, vagy keress ghoulnévre, RC-típusra és CCG-besorolásra.",
        "search_label": "Keresés az SCP-GHOUL archívumban",
        "search_placeholder": "Keresés ghoulnévre, RC-típusra, CCG-re…",
        "result_word": "dosszié",
        "empty_word": "dossziét",
        "empty_hint": "Próbálj másik ghoulnevet, RC-típust, CCG-besorolást vagy veszélyességi osztályt.",
        "doc_kicker": "SCP-GHOUL / TOKYO GHOUL VILÁG",
        "doc_meta_category": "RC-típus",
        "effect_title": "Kagune-hatás",
        "usage_title": "Használat / karantén",
        "notes_title": "RC, CCG és megjegyzések",
        "side_aria": "Az SCP-GHOUL adatai",
        "related_title": "Kapcsolódó ghoul-dossziék",
        "map_title": "Minden SCP-GHOUL",
        "map_note": "Az éppen olvasott ghoul-dosszié kiemelve látható.",
        "pager_prev": "Előző ghoul",
        "pager_next": "Következő ghoul",
        "pager_archive": "Vissza az összes ghoulhoz",
        "page_index": "page-ghoul-index",
        "page_detail": "page-ghoul-detail",
    },
    "sins": {
        "entries": SINS,
        "by_code": SINS_BY_CODE,
        "total": SINS_TOTAL,
        "classes": SINS_CLASSES,
        "site": SINS_SITE,
        "label": "SCP-SINS",
        "nav": "sins",
        "dir": "sins",
        "script": "sins.js",
        "title": "SCP Seven Deadly Sins – A Hét Főbűn világa",
        "hero_title": "A hét főbűn<br> <span>archívuma.</span>",
        "hero_lead": "100 karakter-, képesség- és relikvia-dosszié a The Seven Deadly Sins ihlette világból, SCP-stílusban.",
        "feature1": ("Hét főbűn és klánok", "Főbűnök, parancsolatok, arkangyalok, szent lovagok és relikviák."),
        "feature2": ("Képesség + hatás + korlátozás", "Minden dosszié bemutatja a képesség hatását, használatát és kockázatát."),
        "feature3": ("Külön azonosítók", "Az SCP-SINS sorozat nem keveredik a többi szekcióval."),
        "stats4_label": "Kategória",
        "stats4_value": "12",
        "eyebrow": "01 / SCP-SINS JEGYZÉK",
        "section_title": "Az összes SCP-SINS-dosszié",
        "section_note": "Válassz veszélyességi osztályt, vagy keress névre, kategóriára és képességre. A kártyák teljes felülete kattintható.",
        "search_label": "Keresés az SCP-SINS archívumban",
        "search_placeholder": "Keresés névre, kategóriára, képességre…",
        "result_word": "dosszié",
        "empty_word": "dossziét",
        "empty_hint": "Próbálj másik nevet, kategóriát, képességet vagy veszélyességi osztályt.",
        "doc_kicker": "SCP-SINS / THE SEVEN DEADLY SINS VILÁG",
        "doc_meta_category": "Kategória",
        "effect_title": "Képesség / hatás",
        "usage_title": "Használat / korlátozás",
        "notes_title": "Eredet és megjegyzések",
        "side_aria": "Az SCP-SINS adatai",
        "related_title": "Kapcsolódó dossziék",
        "map_title": "Minden SCP-SINS",
        "map_note": "Az éppen olvasott SCP-SINS-dosszié kiemelve látható.",
        "pager_prev": "Előző SCP-SINS",
        "pager_next": "Következő SCP-SINS",
        "pager_archive": "Vissza az összes SCP-SINS-dossziéhoz",
        "page_index": "page-sins-index",
        "page_detail": "page-sins-detail",
    },
    "shadow": {
        "entries": SHADOWS,
        "by_code": SHADOW_BY_CODE,
        "total": SHADOW_TOTAL,
        "classes": SHADOW_CLASSES,
        "site": SHADOW_SITE,
        "label": "SCP-SHADOW",
        "nav": "shadow",
        "dir": "shadow",
        "script": "shadow.js",
        "title": "SCP-Shadow Slave – Az árnyak rabszolgái",
        "hero_title": "Az árnyékrabszolga<br> <span>archívuma.</span>",
        "hero_lead": "1000 Nightmare Spell ihlette Aspect-, Flaw-, Legacy-, Nightmare- és árnyékdosszié, SCP-stílusban.",
        "feature1": ("Aspect és Flaw", "Minden erőhöz tartozik egy árnyék, egy képesség és egy állandó hiba."),
        "feature2": ("Nightmare és rang", "Dormanttól Divine-ig, a Nightmare-ek és a lélekmagok rendszere."),
        "feature3": ("Külön azonosítók", "Az SCP-SHADOW sorozat nem keveredik a többi szekcióval."),
        "stats4_label": "Kategória",
        "stats4_value": "10",
        "eyebrow": "01 / SCP-SHADOW JEGYZÉK",
        "section_title": "Az összes SCP-SHADOW-dosszié",
        "section_note": "Válassz veszélyességi osztályt, vagy keress névre, kategóriára és képességre. A kártyák teljes felülete kattintható.",
        "search_label": "Keresés az SCP-SHADOW archívumban",
        "search_placeholder": "Keresés névre, kategóriára, képességre…",
        "result_word": "dosszié",
        "empty_word": "dossziét",
        "empty_hint": "Próbálj másik nevet, kategóriát, képességet vagy veszélyességi osztályt.",
        "doc_kicker": "SCP-SHADOW / SHADOW SLAVE VILÁG",
        "doc_meta_category": "Kategória",
        "effect_title": "Képesség / hatás",
        "usage_title": "Használat / korlátozás",
        "notes_title": "Eredet és megjegyzések",
        "side_aria": "Az SCP-SHADOW adatai",
        "related_title": "Kapcsolódó dossziék",
        "map_title": "Minden SCP-SHADOW",
        "map_note": "A teljes SCP-SHADOW-jegyzék az indexoldalon érhető el.",
        "pager_prev": "Előző SCP-SHADOW",
        "pager_next": "Következő SCP-SHADOW",
        "pager_archive": "Vissza az összes SCP-SHADOW-dossziéhoz",
        "page_index": "page-shadow-index",
        "page_detail": "page-shadow-detail",
        "show_map": False,
    },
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
    terkep_current = ' aria-current="page"' if active_nav == "terkep" else ""
    mtf_current = ' aria-current="page"' if active_nav == "mtf" else ""
    devil_current = ' aria-current="page"' if active_nav == "devil" else ""
    pc_current = ' aria-current="page"' if active_nav == "pc" else ""
    item_current = ' aria-current="page"' if active_nav == "item" else ""
    gates_current = ' aria-current="page"' if active_nav == "gates" else ""
    anomaly_current = ' aria-current="page"' if active_nav == "anomaly" else ""
    council_current = ' aria-current="page"' if active_nav == "council" else ""
    gu_current = ' aria-current="page"' if active_nav == "gu" else ""
    ghoul_current = ' aria-current="page"' if active_nav == "ghoul" else ""
    sins_current = ' aria-current="page"' if active_nav == "sins" else ""
    shadow_current = ' aria-current="page"' if active_nav == "shadow" else ""
    library_current = ' aria-current="page"' if active_nav == "library" else ""
    levels_current = ' aria-current="page"' if active_nav == "levels" else ""
    simple_current = ' aria-current="page"' if active_nav == "simple" else ""
    interdimidri_current = ' aria-current="page"' if active_nav == "interdimidri" else ""
    dimension_current = ' aria-current="page"' if active_nav == "dimension" else ""
    scp_group_current = bool(active_id) or active_nav in {
        "devil", "pc", "item", "gates", "anomaly", "gu", "ghoul", "sins",
        "shadow", "simple",
    }
    scp_group_class = " is-current" if scp_group_current else ""

    return f"""
<header class="site-header">
  <div class="wrap site-header__inner">
    <a class="brand" href="{prefix}index.html" aria-label="SCP Entitásarchívum – főoldal">
      <span class="brand__mark brand__mark--logo" aria-hidden="true"><img src="{prefix}assets/scp-logo.svg" alt=""></span>
      <span class="brand__text"><strong>SCP</strong><small>ENTITÁS-ARCHÍVUM</small></span>
    </a>
    <nav class="site-nav" aria-label="Fő navigáció">
      <a class="site-nav__link" href="{prefix}index.html"{archive_current}>Archívum</a>
      <a class="site-nav__link" href="{prefix}terkep/index.html"{terkep_current}>Térkép</a>
      <details class="nav-dropdown{scp_group_class}" data-nav-dropdown>
        <summary class="nav-dropdown__summary" aria-label="SCP-szekciók megnyitása">SCP <span class="nav-dropdown__chevron" aria-hidden="true">▾</span></summary>
        <div class="nav-dropdown__panel" aria-label="SCP-szekciók">
          <p class="nav-dropdown__eyebrow">SCP-szekciók</p>
          <a class="nav-dropdown__link" href="{prefix}index.html#jegyzek">SCP-főarchívum</a>
          <a class="nav-dropdown__link" href="{prefix}devil/index.html"{devil_current}>SCP-DEVIL</a>
          <a class="nav-dropdown__link" href="{prefix}pc/index.html"{pc_current}>SCP-PC</a>
          <a class="nav-dropdown__link" href="{prefix}item/index.html"{item_current}>SCP-ITEM</a>
          <a class="nav-dropdown__link" href="{prefix}gates/index.html"{gates_current}>SCP-GATES</a>
          <a class="nav-dropdown__link" href="{prefix}anomaly/index.html"{anomaly_current}>SCP-ANOMALY</a>
          <a class="nav-dropdown__link" href="{prefix}gu/index.html"{gu_current}>SCP-GU</a>
          <a class="nav-dropdown__link" href="{prefix}ghoul/index.html"{ghoul_current}>SCP-GHOUL</a>
          <a class="nav-dropdown__link" href="{prefix}sins/index.html"{sins_current}>SCP-SINS</a>
          <a class="nav-dropdown__link" href="{prefix}shadow/index.html"{shadow_current}>SCP-SHADOW</a>
          <a class="nav-dropdown__link" href="{prefix}scp-7k/index.html"{simple_current}>SCP-7K</a>
        </div>
      </details>
      <a class="site-nav__link" href="{prefix}mtf/index.html"{mtf_current}>MTF</a>
      <a class="site-nav__link" href="{prefix}library/index.html"{library_current}>Könyvtár</a>
      <a class="site-nav__link" href="{prefix}levels/index.html"{levels_current}>Szintek</a>
      <a class="site-nav__link" href="{prefix}council/index.html"{council_current}>Tanácsok</a>
      <a class="site-nav__link" href="{prefix}interdimidri/index.html"{interdimidri_current}>Interdimidri</a>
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
        <span>{TOTAL} teljes SCP · {SIMPLE_TOTAL} egyszerű SCP · {MTF_TOTAL} MTF · {DEVIL_TOTAL} SCP-DEVIL · {PC_TOTAL} SCP-PC · {ITEM_TOTAL} SCP-ITEM · {GATES_TOTAL} SCP-GATES · {ANOMALY_TOTAL} SCP-ANOMALY · {GU_TOTAL} SCP-GU · {GHOUL_TOTAL} SCP-GHOUL · {SINS_TOTAL} SCP-SINS · {SHADOW_TOTAL} SCP-SHADOW · {LIBRARY_TOTAL} könyv · {LEVELS_TOTAL} szint · {INTERDIMIDRI_TOTAL} Interdimidri · {COUNCIL_TOTAL} tanács · {DIMENSION_TOTAL} interdimenziós</span>
      </div>
    </div>
    <p class="site-footer__note">Rajongói archívum. Nem hivatalos SCP Foundation- és Chainsaw Man-kiadvány.</p>
    <div class="site-footer__links">
      <a href="{prefix}index.html">Archívum</a>
      <a href="{prefix}terkep/index.html">Térkép</a>
      <a href="{prefix}mtf/index.html">MTF</a>
      <a href="{prefix}library/index.html">Könyvtár</a>
      <a href="{prefix}levels/index.html">Szintek</a>
      <a href="{prefix}council/index.html">Tanácsok</a>
      <a href="{prefix}interdimidri/index.html">Interdimidri</a>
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
    extra_styles: tuple[str, ...] = (),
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
    styles = "".join(
        f'  <link rel="stylesheet" href="{prefix}assets/{name}">\n'
        for name in extra_styles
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
{styles}</head>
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
        <a class="button button--ghost" href="terkep/index.html">Világtérkép <span aria-hidden="true">→</span></a>
        <a class="button button--ghost" href="scp/scp-001.html">SCP-001 megnyitása <span aria-hidden="true">→</span></a>
        <a class="button button--ghost" href="mtf/index.html">MTF-egységek <span aria-hidden="true">→</span></a>
        <a class="button button--ghost" href="devil/index.html">SCP-DEVIL <span aria-hidden="true">→</span></a>
        <a class="button button--ghost" href="pc/index.html">SCP-PC <span aria-hidden="true">→</span></a>
        <a class="button button--ghost" href="item/index.html">SCP-ITEM <span aria-hidden="true">→</span></a>
        <a class="button button--ghost" href="gates/index.html">SCP-GATES <span aria-hidden="true">→</span></a>
        <a class="button button--ghost" href="anomaly/index.html">SCP-ANOMALY <span aria-hidden="true">→</span></a>
        <a class="button button--ghost" href="gu/index.html">SCP-GU <span aria-hidden="true">→</span></a>
        <a class="button button--ghost" href="ghoul/index.html">SCP-GHOUL <span aria-hidden="true">→</span></a>
        <a class="button button--ghost" href="sins/index.html">SCP-SINS <span aria-hidden="true">→</span></a>
        <a class="button button--ghost" href="shadow/index.html">SCP-SHADOW <span aria-hidden="true">→</span></a>
        <a class="button button--ghost" href="library/index.html">Illuminatus Könyvtár <span aria-hidden="true">→</span></a>
        <a class="button button--ghost" href="levels/index.html">Keter+ szintek <span aria-hidden="true">→</span></a>
        <a class="button button--ghost" href="scp-7k/index.html">7K SCP <span aria-hidden="true">→</span></a>
        <a class="button button--ghost" href="interdimidri/index.html">Interdimidri <span aria-hidden="true">→</span></a>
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
      <p class="section-head__note">A fő SCP-jegyzéken kívül tizenhat önálló szekció érhető el. Mindegyik saját dossziékkal és keresővel rendelkezik.</p>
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
        <span>Reset-hurkok, vírusok, rootkitok és újraindítási anomáliák.</span>
        <span class="hub-card__arrow" aria-hidden="true">→</span>
      </a>
      <a class="hub-card" href="item/index.html">
        <span class="hub-card__meta">{ITEM_TOTAL:02d} tárgy</span>
        <strong>SCP-ITEM</strong>
        <span>100 jótékony, pozitív tárgy: hatás, használat, eredet.</span>
        <span class="hub-card__arrow" aria-hidden="true">→</span>
      </a>
      <a class="hub-card" href="gates/index.html">
        <span class="hub-card__meta">{GATES_TOTAL:02d} kapu</span>
        <strong>SCP-GATES</strong>
        <span>100 kapu, átjáró és határpont, kiszámítható dossziékban.</span>
        <span class="hub-card__arrow" aria-hidden="true">→</span>
      </a>
      <a class="hub-card" href="anomaly/index.html">
        <span class="hub-card__meta">{ANOMALY_TOTAL:02d} jelenség</span>
        <strong>SCP-ANOMALY</strong>
        <span>100 vegyes, klasszikus SCP-stílusú, dokumentált anomália.</span>
        <span class="hub-card__arrow" aria-hidden="true">→</span>
      </a>
      <a class="hub-card" href="council/index.html">
        <span class="hub-card__meta">{COUNCIL_TOTAL:02d} tanács</span>
        <strong>Tanácsok</strong>
        <span>O3, O5, O7, O9 és O11 – öt külön tanács, öt hatáskör.</span>
        <span class="hub-card__arrow" aria-hidden="true">→</span>
      </a>
      <a class="hub-card" href="gu/index.html">
        <span class="hub-card__meta">{GU_TOTAL:02d} Gu</span>
        <strong>SCP-GU</strong>
        <span>265 Gu a Reverend Insanity ihlette interdimenziós világból.</span>
        <span class="hub-card__arrow" aria-hidden="true">→</span>
      </a>
      <a class="hub-card" href="ghoul/index.html">
        <span class="hub-card__meta">{GHOUL_TOTAL:02d} ghoul</span>
        <strong>SCP-GHOUL</strong>
        <span>100 Tokyo Ghoul ihlette ghoul-, kagune- és CCG-dosszié.</span>
        <span class="hub-card__arrow" aria-hidden="true">→</span>
      </a>
      <a class="hub-card" href="sins/index.html">
        <span class="hub-card__meta">{SINS_TOTAL:02d} dosszié</span>
        <strong>SCP-SINS</strong>
        <span>100 The Seven Deadly Sins ihlette karakter-, képesség- és relikvia-dosszié.</span>
        <span class="hub-card__arrow" aria-hidden="true">→</span>
      </a>
      <a class="hub-card" href="shadow/index.html">
        <span class="hub-card__meta">{SHADOW_TOTAL} dosszié</span>
        <strong>SCP-Shadow Slave</strong>
        <span>1000 Nightmare Spell ihlette Aspect-, Flaw-, Legacy- és árnyékdosszié.</span>
        <span class="hub-card__arrow" aria-hidden="true">→</span>
      </a>
      <a class="hub-card" href="library/index.html">
        <span class="hub-card__meta">{LIBRARY_TOTAL} kötet</span>
        <strong>Illuminatus Könyvtár</strong>
        <span>1472 névvel ellátott, generált könyv külön katalógusban.</span>
        <span class="hub-card__arrow" aria-hidden="true">→</span>
      </a>
      <a class="hub-card" href="levels/index.html">
        <span class="hub-card__meta">{LEVELS_TOTAL} szint</span>
        <strong>Keter feletti szintek</strong>
        <span>Fidra · Didra · Sidra · Asidra · Kadria · Daria – külön magyarázatokkal.</span>
        <span class="hub-card__arrow" aria-hidden="true">→</span>
      </a>
      <a class="hub-card" href="scp-7k/index.html">
        <span class="hub-card__meta">{SIMPLE_TOTAL} egyszerű SCP</span>
        <strong>SCP-7K</strong>
        <span>4000 rövid katalógusbejegyzés a 3000 teljes dosszié mellett.</span>
        <span class="hub-card__arrow" aria-hidden="true">→</span>
      </a>
      <a class="hub-card" href="interdimidri/index.html">
        <span class="hub-card__meta">{INTERDIMIDRI_TOTAL:02d} meta-dosszié</span>
        <strong>Interdimidri</strong>
        <span>A Dimenzió fölött: 100 glyph-nyelvű fölérendelt dosszié.</span>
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
      <p class="section-head__note">Válassz egy azonosítót, vagy szűrj sorozat és szöveg alapján. A kártyák teljes felülete kattintható. Az MTF, SCP-DEVIL, SCP-PC, SCP-ITEM, SCP-GATES, SCP-ANOMALY, SCP-GU, SCP-GHOUL, SCP-SINS, SCP-SHADOW, Illuminatus Könyvtár, Keter+ szintek, 7K SCP, Interdimidri, a Tanácsok és az Interdimensionális szekció külön érhető el: <a class="meta-link" href="mtf/index.html">MTF →</a> · <a class="meta-link" href="devil/index.html">SCP-DEVIL →</a> · <a class="meta-link" href="pc/index.html">SCP-PC →</a> · <a class="meta-link" href="item/index.html">SCP-ITEM →</a> · <a class="meta-link" href="gates/index.html">SCP-GATES →</a> · <a class="meta-link" href="anomaly/index.html">SCP-ANOMALY →</a> · <a class="meta-link" href="gu/index.html">SCP-GU →</a> · <a class="meta-link" href="ghoul/index.html">SCP-GHOUL →</a> · <a class="meta-link" href="sins/index.html">SCP-SINS →</a> · <a class="meta-link" href="shadow/index.html">SCP-SHADOW →</a> · <a class="meta-link" href="library/index.html">Könyvtár →</a> · <a class="meta-link" href="levels/index.html">Szintek →</a> · <a class="meta-link" href="scp-7k/index.html">7K SCP →</a> · <a class="meta-link" href="interdimidri/index.html">Interdimidri →</a> · <a class="meta-link" href="council/index.html">Tanácsok →</a> · <a class="meta-link" href="dimension/index.html">Dimenzió →</a></p>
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


WORLD_MAP_SECTION_LABELS = {
    "scp": "SCP-főarchívum",
    "devil": "SCP-DEVIL",
    "shadow": "SCP-Shadow Slave",
    "sins": "SCP-SINS",
    "item": "SCP-ITEM",
    "gates": "SCP-GATES",
    "anomaly": "SCP-ANOMALY",
    "gu": "SCP-GU",
    "ghoul": "SCP-GHOUL",
    "pc": "SCP-PC",
    "mtf": "MTF",
    "interdimidri": "Interdimidri",
    "dimension": "Dimenzió",
    "council": "Tanácsok",
    "levels": "Keter+ szintek",
    "library": "Illuminatus Könyvtár",
    "catalog": "Kompakt katalógusok",
}

WORLD_MAP_SECTION_ORDER = (
    "scp", "devil", "shadow", "sins", "item", "gates", "anomaly", "gu",
    "ghoul", "pc", "mtf", "interdimidri", "dimension", "council",
    "levels", "library", "catalog",
)


def _map_summary(value: str, limit: int = 180) -> str:
    text = " ".join(str(value or "").split())
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


def build_world_map_markers() -> tuple[list[dict], dict[str, int]]:
    markers: list[dict] = []

    def add(
        section: str,
        code: str,
        name: str,
        url: str,
        category: str = "",
        danger_class: str = "",
        summary: str = "",
    ) -> None:
        x, y = marker_position(section, code)
        markers.append(
            {
                "section": section,
                "section_label": WORLD_MAP_SECTION_LABELS[section],
                "code": code,
                "name": name,
                "url": url,
                "category": category,
                "danger_class": danger_class,
                "summary": _map_summary(summary),
                "x": x,
                "y": y,
            }
        )

    for item in SCPS:
        add(
            "scp",
            f"SCP-{item['id']}",
            item["title"],
            f"../scp/scp-{item['id']}.html",
            "SCP-dokumentum",
            item_class(item),
            body_text(item),
        )
    for item in DEVIL_FULL:
        add(
            "devil",
            item["code"],
            item["name"],
            f"../devil/{item['slug']}.html",
            item.get("concept", "SCP-DEVIL"),
            item["danger_class"],
            item.get("role", item.get("description", [""])[0]),
        )
    for item in SHADOWS:
        add(
            "shadow",
            item["code"],
            item["name"],
            f"../shadow/{item['slug']}.html",
            item.get("category", "Shadow Slave"),
            item["danger_class"],
            item.get("effect", ""),
        )
    for item in SINS:
        add(
            "sins",
            item["code"],
            item["name"],
            f"../sins/{item['slug']}.html",
            item.get("category", "The Seven Deadly Sins"),
            item["danger_class"],
            item.get("effect", ""),
        )
    for item in ITEM_FULL:
        add(
            "item",
            item["code"],
            item["name"],
            f"../item/{item['slug']}.html",
            item.get("category", "SCP-ITEM"),
            item["danger_class"],
            item.get("effect", ""),
        )
    for item in GATES:
        add(
            "gates",
            item["code"],
            item["name"],
            f"../gates/{item['slug']}.html",
            item.get("category", "SCP-GATES"),
            item["danger_class"],
            item.get("effect", ""),
        )
    for item in ANOMALIES:
        add(
            "anomaly",
            item["code"],
            item["name"],
            f"../anomaly/{item['slug']}.html",
            item.get("category", "SCP-ANOMALY"),
            item["danger_class"],
            item.get("effect", ""),
        )
    for item in GUS:
        add(
            "gu",
            item["code"],
            item["name"],
            f"../gu/{item['slug']}.html",
            item.get("gu_path", "SCP-GU"),
            item["danger_class"],
            f"{item.get('gu_rank', '')} rank · {item.get('gu_chapter', '')}".strip(" ·"),
        )
    for item in GHOULS:
        add(
            "ghoul",
            item["code"],
            item["name"],
            f"../ghoul/{item['slug']}.html",
            item.get("rc_type", "SCP-GHOUL"),
            item["danger_class"],
            item.get("effect", ""),
        )
    for item in PCS:
        add(
            "pc",
            item["code"],
            item["name"],
            f"../pc/{item['slug']}.html",
            item.get("category", "SCP-PC"),
            item["danger_class"],
            item.get("role", item.get("effect", "")),
        )
    for item in MTFS:
        add(
            "mtf",
            item["code"],
            item["name"],
            f"../mtf/{item['slug']}.html",
            item.get("category", "MTF"),
            "",
            item.get("role", ""),
        )
    for item in INTERDIMIDRI:
        add(
            "interdimidri",
            item["code"],
            item["name"],
            f"../interdimidri/{item['slug']}.html",
            item.get("category", "Interdimidri"),
            item["danger_class"],
            item.get("effect", item.get("translation", "")),
        )
    for item in DIMENSION_SCPS:
        add(
            "dimension",
            f"SCP-{item['id']}",
            item["title"],
            f"../dimension/{item['slug']}.html",
            item.get("dimension_class", "Interdimensionális"),
            item_class(item),
            body_text(item),
        )
    for item in COUNCILS:
        add(
            "council",
            item["code"],
            item["name"],
            f"../council/{item['slug']}.html",
            item.get("domain", "Tanács"),
            "",
            item.get("role", ""),
        )
    for item in LEVELS:
        add(
            "levels",
            item["code"],
            item["name"],
            "../levels/index.html",
            item.get("tier", "Keter+"),
            "",
            item.get("summary", ""),
        )
    for book in BOOKS:
        add(
            "library",
            book["catalog"],
            book["title"],
            "../library/index.html",
            book.get("category", "Könyv"),
            "",
            f"{book.get('author', '')} · {book.get('year', '')} · {book.get('shelf', '')}",
        )
    add(
        "catalog",
        "SCP-7K",
        "SCP-7K katalógus",
        "../scp-7k/index.html",
        "Kompakt katalógus",
        "",
        "4000 egyszerű SCP-katalógusbejegyzés.",
    )
    add(
        "catalog",
        "SCP-DEVIL-3K",
        "SCP-DEVIL-3K katalógus",
        "../devil-3k/index.html",
        "Kompakt katalógus",
        "",
        "3000 egyszerű SCP-DEVIL katalógusbejegyzés.",
    )
    add(
        "catalog",
        "SCP-ITEM-10K",
        "SCP-ITEM-10K katalógus",
        "../item-10k/index.html",
        "Kompakt katalógus",
        "",
        "9900 egyszerű SCP-ITEM katalógusbejegyzés.",
    )
    counts = dict(Counter(marker["section"] for marker in markers))
    return markers, counts


def build_world_map_index(markers: list[dict], counts: dict[str, int]) -> str:
    filters = [
        '<button class="map-chip is-active" type="button" data-map-filter="all" aria-pressed="true">Mind <span>'
        + str(len(markers))
        + "</span></button>"
    ]
    for key in WORLD_MAP_SECTION_ORDER:
        if key not in counts:
            continue
        filters.append(
            f'<button class="map-chip" type="button" data-map-filter="{key}" aria-pressed="false">'
            f'<span class="map-chip__dot" style="background:{REGIONS[key]["color"]}"></span>'
            f'{esc(WORLD_MAP_SECTION_LABELS[key])} <span>{counts[key]}</span></button>'
        )

    body = f"""
<main id="tartalom" class="worldmap-page">
  <section class="worldmap-layout" aria-label="Az archívum világtérképe">
    <aside class="worldmap-sidebar">
      <div class="worldmap-sidebar__head">
        <p class="eyebrow">VILÁGTÉRKÉP / SEED-ALAPÚ</p>
        <h1>Az archívum<br><span>térképe.</span></h1>
        <p>Minden teljes dosszié egy marker, a kompakt katalógusok pedig külön kapuk. A pozíciók generáltak, de a seed miatt minden buildnél ugyanazok maradnak.</p>
        <p class="worldmap-seed">SEED · <code>{esc(MAP_SEED)}</code></p>
      </div>
      <label class="worldmap-search">
        <span class="sr-only">Keresés a térképen</span>
        <input type="search" placeholder="Keresés kódra, névre, kategóriára…" autocomplete="off" spellcheck="false" data-map-search>
      </label>
      <div class="worldmap-filters" data-map-filters>{"".join(filters)}</div>
      <div class="worldmap-sidebar__foot">
        <p><strong data-map-count>{len(markers)}</strong> marker megjelenítve</p>
        <button class="text-button" type="button" data-map-reset>Szűrők törlése</button>
      </div>
    </aside>

    <section class="worldmap-stage">
      <div class="worldmap-stage__bar">
        <div>
          <p class="eyebrow">INTERAKTÍV TÉRKÉP</p>
          <strong data-map-status>{len(markers)} marker · seed alapján generálva</strong>
        </div>
        <div class="worldmap-stage__actions">
          <button class="button button--ghost button--small" type="button" data-map-fit>Nézet reset</button>
          <button class="button button--ghost button--small" type="button" data-map-fullscreen>Teljes képernyő</button>
        </div>
      </div>
      <div id="world-map" class="worldmap-canvas" data-map-seed="{esc(MAP_SEED)}" data-map-width="{MAP_WIDTH}" data-map-height="{MAP_HEIGHT}" aria-label="Interaktív képzeletbeli világtérkép"></div>
    </section>
  </section>
</main>"""

    return shell(
        title=f"Világtérkép – {len(markers)} marker // {SITE['meta']['title']}",
        description="Seed-alapú, interaktív képzeletbeli világtérkép az SCP Entitásarchívum szekcióihoz.",
        prefix="../",
        body=body,
        page_class="page-worldmap",
        active_nav="terkep",
        extra_styles=(
            "vendor/leaflet/leaflet.css",
            "vendor/leaflet/MarkerCluster.css",
            "vendor/leaflet/MarkerCluster.Default.css",
            "worldmap.css",
        ),
        extra_scripts=(
            "vendor/leaflet/leaflet.js",
            "vendor/leaflet/leaflet.markercluster.js",
            "worldmap.js",
        ),
    )


def build_world_map_payload(markers: list[dict], counts: dict[str, int]) -> dict:
    return {
        "seed": MAP_SEED,
        "width": MAP_WIDTH,
        "height": MAP_HEIGHT,
        "sections": [
            {
                "key": key,
                "label": WORLD_MAP_SECTION_LABELS[key],
                "color": REGIONS[key]["color"],
                "count": counts[key],
            }
            for key in WORLD_MAP_SECTION_ORDER
            if key in counts
        ],
        "regions": [
            {
                "key": key,
                "label": REGIONS[key]["label"],
                "color": REGIONS[key]["color"],
                "x": REGIONS[key]["cx"],
                "y": REGIONS[key]["cy"],
                "count": counts.get(key, 0),
            }
            for key in WORLD_MAP_SECTION_ORDER
            if key in REGIONS
        ],
        "markers": markers,
    }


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
    cards = "".join(devil_card(item, index) for index, item in enumerate(DEVIL_FULL))
    class_counts = {
        danger_class: sum(
            1 for item in DEVIL_FULL if item["danger_class"] == danger_class
        )
        for danger_class in DEVIL_CLASSES
    }
    chips = [
        f'<button class="chip is-active" type="button" data-devil-filter="all" aria-pressed="true">Mind <span>{DEVIL_FULL_TOTAL}</span></button>'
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
      <p class="hero__lead">{esc(DEVIL_SITE['meta']['subtitle'])} A Chainsaw Man univerzum ihlette dossziék SCP-stílusban. Az első 2000 teljes dosszié, a 2001–5000 közötti 3000 egyszerű katalógusbejegyzés.</p>
      <div class="hero__actions">
        <a class="button button--primary" href="#jegyzek">Dossziék megnyitása <span aria-hidden="true">↓</span></a>
        <a class="button button--ghost" href="../index.html">Vissza az SCP-archívumhoz <span aria-hidden="true">→</span></a>
      </div>
      <dl class="stats">
        <div class="stats__item"><dt>Összes</dt><dd>{DEVIL_TOTAL}</dd></div>
        <div class="stats__item"><dt>Teljes dosszié</dt><dd>{DEVIL_FULL_TOTAL}</dd></div>
        <div class="stats__item"><dt>Egyszerű</dt><dd>{DEVIL_SIMPLE_TOTAL}</dd></div>
        <div class="stats__item"><dt>Osztály</dt><dd>{len(DEVIL_CLASSES):02d}</dd></div>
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
      <p class="section-head__note">Itt a 2000 teljes dosszié látható. A 3000 egyszerű ördög külön katalógusban van: <a class="meta-link" href="../devil-3k/index.html">SCP-DEVIL-3K →</a> A kártyák teljes felülete kattintható.</p>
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
      <p aria-live="polite"><strong data-devil-count>{DEVIL_FULL_TOTAL}</strong> teljes dosszié megjelenítve</p>
      <button class="text-button" type="button" data-devil-reset hidden>Szűrők törlése</button>
    </div>

    <div class="card-grid" data-devil-grid>
      {cards}
    </div>

    <div class="empty-state" data-devil-empty hidden>
      <span class="empty-state__code" aria-hidden="true">0 / {DEVIL_FULL_TOTAL:03d}</span>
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


def build_devil_simple_index() -> str:
    cards = []
    for index, item in enumerate(DEVIL_SIMPLE):
        search = " ".join(
            [item["code"], item["name"], item.get("alias", ""), item.get("concept", ""), item.get("role", ""), item["danger_class"], item["status"]]
        )
        cards.append(
            f"""
      <article class="simple-card" id="{esc(item['slug'])}" data-devil3k-card data-class="{esc(item['danger_class'])}" data-search="{esc(search)}" style="--i:{index % 12}">
        <span class="simple-card__top">
          <span class="simple-card__id">{esc(item['code'])}</span>
          <span class="simple-card__class simple-card__class--{item['danger_class'].lower()}">{esc(item['danger_class'])}</span>
        </span>
        <h3 class="simple-card__title">{esc(item['name'])}</h3>
        <p class="simple-card__category">{esc(item.get('alias', ''))} · {esc(item['status'])}</p>
        <p class="simple-card__summary">{esc(item.get('role', ''))}</p>
        <p class="simple-card__containment">{esc(item.get('concept', ''))}</p>
      </article>"""
        )
    class_counts = {
        name: sum(1 for item in DEVIL_SIMPLE if item["danger_class"] == name)
        for name in DEVIL_CLASSES
    }
    chips = [
        f'<button class="chip is-active" type="button" data-devil3k-filter="all" aria-pressed="true">Mind <span>{DEVIL_SIMPLE_TOTAL}</span></button>'
    ]
    for name in DEVIL_CLASSES:
        chips.append(
            f'<button class="chip" type="button" data-devil3k-filter="{name}" aria-pressed="false">{name.upper()} <span>{class_counts[name]}</span></button>'
        )

    body = f"""
<main id="tartalom">
  <section class="hero">
    <div class="wrap hero__inner">
      <p class="kicker"><img class="kicker__logo" src="../assets/scp-logo.svg" alt=""><span class="kicker__line" aria-hidden="true"></span>BELSŐ ARCHÍVUM<span class="kicker__sep">/</span>SCP-DEVIL-3K</p>
      <h1 class="hero__title">Háromezer<br> <span>egyszerű ördög.</span></h1>
      <p class="hero__lead">A 2001–5000 közötti SCP-DEVIL katalógus rövid, kereshető bejegyzésekkel. A 2000 teljes dosszié a külön SCP-DEVIL szekcióban marad.</p>
      <div class="hero__actions">
        <a class="button button--primary" href="#katalogus">Katalógus megnyitása <span aria-hidden="true">↓</span></a>
        <a class="button button--ghost" href="../devil/index.html">Teljes SCP-DEVIL dossziék <span aria-hidden="true">→</span></a>
      </div>
      <dl class="stats">
        <div class="stats__item"><dt>Egyszerű ördög</dt><dd>{DEVIL_SIMPLE_TOTAL}</dd></div>
        <div class="stats__item"><dt>Teljes dosszié</dt><dd>{DEVIL_FULL_TOTAL}</dd></div>
        <div class="stats__item"><dt>Összes</dt><dd>{DEVIL_TOTAL}</dd></div>
        <div class="stats__item"><dt>Osztály</dt><dd>{len(DEVIL_CLASSES):02d}</dd></div>
      </dl>
    </div>
  </section>

  <div class="wrap">
    <div class="feature-strip" aria-label="Az SCP-DEVIL-3K jellemzői">
      <div class="feature"><span class="feature__num">01</span><div><strong>3000 egyszerű ördög</strong><span>SCP-DEVIL-2001 – SCP-DEVIL-5000.</span></div></div>
      <div class="feature"><span class="feature__num">02</span><div><strong>Külön katalógus</strong><span>Nem teljes dossziék, hanem kereshető katalógusbejegyzések.</span></div></div>
      <div class="feature"><span class="feature__num">03</span><div><strong>2000 teljes dosszié</strong><span>A klasszikus és szerződéses SCP-DEVIL-oldalak külön szekcióban.</span></div></div>
    </div>
  </div>

  <section class="archive wrap" id="katalogus" aria-labelledby="devil3k-cim">
    <div class="section-head">
      <div><p class="eyebrow">01 / SCP-DEVIL-3K KATALÓGUS</p><h2 id="devil3k-cim">Egyszerű ördögök</h2></div>
      <p class="section-head__note">Keress kódra, névre, fogalomra vagy osztályra. A kártyák nem nyitnak külön oldalt.</p>
    </div>
    <div class="toolbar">
      <div class="searchbox">
        <svg class="searchbox__icon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"></circle><path d="m16 16 4.2 4.2"></path></svg>
        <label class="sr-only" for="devil3k-search">Keresés az SCP-DEVIL-3K katalógusban</label>
        <input id="devil3k-search" type="search" placeholder="Keresés kódra, névre, fogalomra…" autocomplete="off" spellcheck="false" data-devil3k-search>
        <kbd class="searchbox__key" aria-hidden="true">/</kbd>
      </div>
      <div class="chips" role="group" aria-label="Szűrés veszélyességi osztály szerint">{"".join(chips)}</div>
    </div>
    <div class="results-line">
      <p aria-live="polite"><strong data-devil3k-count>{DEVIL_SIMPLE_TOTAL}</strong> egyszerű ördög megjelenítve</p>
      <button class="text-button" type="button" data-devil3k-reset hidden>Szűrők törlése</button>
    </div>
    <div class="scp7k-grid" data-devil3k-grid>{"".join(cards)}</div>
    <div class="empty-state" data-devil3k-empty hidden>
      <span class="empty-state__code" aria-hidden="true">0 / {DEVIL_SIMPLE_TOTAL}</span>
      <h3>Nincs találat</h3>
      <p>Próbálj másik kódot, nevet, fogalmat vagy osztályt.</p>
      <button class="button button--ghost button--small" type="button" data-devil3k-reset>Összes egyszerű ördög megjelenítése</button>
    </div>
    <p class="franchise-note">{esc(DEVIL_SITE['meta']['disclaimer'])}</p>
  </section>
</main>"""

    return shell(
        title=f"SCP-DEVIL-3K – {DEVIL_SIMPLE_TOTAL} egyszerű ördög // {SITE['meta']['title']}",
        description="3000 egyszerű SCP-DEVIL katalógusbejegyzés a 2000 teljes dosszié mellett.",
        prefix="../",
        body=body,
        page_class="page-devil-3k-index",
        active_nav="devil",
        extra_scripts=("devil3k.js",),
    )


def devil_pager(item: dict) -> str:
    index = DEVIL_FULL.index(item)
    previous = DEVIL_FULL[index - 1] if index > 0 else None
    following = DEVIL_FULL[index + 1] if index < DEVIL_FULL_TOTAL - 1 else None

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
        count = sum(
            1 for devil in DEVIL_FULL if devil["danger_class"] == danger_class
        )
        groups.append(
            f'<div class="map-group">'
            f'<p class="map-group__label">{danger_class.upper()} <span>/ {count} ÖRDÖG</span></p>'
            f'<div class="map-grid"><a class="map__item" href="index.html">Teljes lista →</a></div>'
            f"</div>"
        )

    return f"""
<section class="archive-map wrap" aria-labelledby="devil-terkep-cim">
  <div class="section-head section-head--compact">
    <div>
      <p class="eyebrow">02 / VESZÉLYESSÉGI OSZTÁLYOK</p>
      <h2 id="devil-terkep-cim">Minden SCP-DEVIL</h2>
    </div>
    <p class="section-head__note">A teljes 5000-es jegyzék az <a class="meta-link" href="index.html">SCP-DEVIL-indexen</a>, a 3000 egyszerű ördög pedig a <a class="meta-link" href="../devil-3k/index.html">SCP-DEVIL-3K katalógusban</a> érhető el.</p>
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
      <p class="hero__lead">{esc(PC_SITE['meta']['subtitle'])} Számítógépek, szerverek, boot-folyamatok, vírusok, rootkitok és visszaállítási pontok SCP-stílusú dossziékban, saját SCP-PC azonosítókkal.</p>
      <div class="hero__actions">
        <a class="button button--primary" href="#jegyzek">Dossziék megnyitása <span aria-hidden="true">↓</span></a>
        <a class="button button--ghost" href="../index.html">Vissza az SCP-archívumhoz <span aria-hidden="true">→</span></a>
      </div>
      <dl class="stats">
        <div class="stats__item"><dt>Entitás</dt><dd>{PC_TOTAL:02d}</dd></div>
        <div class="stats__item"><dt>Osztály</dt><dd>{len(PC_CLASSES):02d}</dd></div>
        <div class="stats__item"><dt>Dosszié</dt><dd>{PC_TOTAL:02d}</dd></div>
        <div class="stats__item"><dt>Témakör</dt><dd>20</dd></div>
      </dl>
    </div>
  </section>

  <div class="wrap">
    <div class="feature-strip" aria-label="Az SCP-PC szekció jellemzői">
      <div class="feature">
        <span class="feature__num">01</span>
        <div><strong>Resetek és vírusok</strong><span>Újraindítási hurkok, malware, féreg, trójai és bootkit.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">02</span>
        <div><strong>Szerver, malware, IT</strong><span>Szerver-szellemek, rootkit, DLL-árnyék, cache-mérgezés és firmware.</span></div>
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


def item_search_blob(item: dict) -> str:
    return " ".join(
        [
            item["code"],
            item["name"],
            item.get("alias", ""),
            item.get("category", ""),
            item.get("effect", ""),
            item.get("usage", ""),
            item.get("origin", ""),
            item.get("quote", ""),
            item.get("danger_class", ""),
            item.get("status", ""),
            *[str(paragraph) for paragraph in item.get("description", [])],
            *[str(entry) for entry in item.get("benefits", [])],
            *[str(entry) for entry in item.get("instructions", [])],
            *[str(entry) for entry in item.get("notes", [])],
        ]
    )


def item_card(item: dict, index: int) -> str:
    return f"""
      <a class="card" href="{item['slug']}.html" data-item-card data-class="{esc(item['danger_class'])}" data-search="{esc(item_search_blob(item))}" aria-label="{esc(item['code'])} – {esc(item['name'])} dosszié megnyitása" style="--i:{index % 12}">
        <span class="card__top">
          <span class="card__id">{esc(item['code'])}</span>
          <span class="card__series">{esc(item['danger_class'].upper())}</span>
        </span>
        <h3 class="card__title">{esc(item['name'])}</h3>
        <span class="card__excerpt">{esc(item.get('effect', ''))}</span>
        <span class="card__cta">Dosszié megnyitása <span class="card__arrow" aria-hidden="true">→</span></span>
      </a>"""


def build_item_index() -> str:
    cards = "".join(item_card(item, index) for index, item in enumerate(ITEM_FULL))
    class_counts = {
        danger_class: sum(
            1 for item in ITEM_FULL if item["danger_class"] == danger_class
        )
        for danger_class in ITEM_CLASSES
    }
    chips = [
        f'<button class="chip is-active" type="button" data-item-filter="all" aria-pressed="true">Mind <span>{ITEM_FULL_TOTAL}</span></button>'
    ]
    for danger_class in ITEM_CLASSES:
        chips.append(
            f'<button class="chip" type="button" data-item-filter="{danger_class}" aria-pressed="false">{danger_class.upper()} <span>{class_counts[danger_class]}</span></button>'
        )

    body = f"""
<main id="tartalom">
  <section class="hero">
    <div class="wrap hero__inner">
      <p class="kicker"><img class="kicker__logo" src="../assets/scp-logo.svg" alt=""><span class="kicker__line" aria-hidden="true"></span>BELSŐ ARCHÍVUM<span class="kicker__sep">/</span>SCP-ITEM</p>
      <h1 class="hero__title">A jó tárgyak<br> <span>archívuma.</span></h1>
      <p class="hero__lead">{esc(ITEM_SITE['meta']['subtitle'])} Segítő, gyógyító, szerencsét hozó és emléket őrző eszközök SCP-stílusú, de kifejezetten barátságos dossziékban. Az első 100 teljes dosszié, a 101–10000 közötti 9900 egyszerű katalógusbejegyzés.</p>
      <div class="hero__actions">
        <a class="button button--primary" href="#jegyzek">Teljes dossziék megnyitása <span aria-hidden="true">↓</span></a>
        <a class="button button--ghost" href="../item-10k/index.html">10 000-es katalógus <span aria-hidden="true">→</span></a>
      </div>
      <dl class="stats">
        <div class="stats__item"><dt>Összes</dt><dd>{ITEM_TOTAL}</dd></div>
        <div class="stats__item"><dt>Teljes dosszié</dt><dd>{ITEM_FULL_TOTAL}</dd></div>
        <div class="stats__item"><dt>Egyszerű</dt><dd>{ITEM_SIMPLE_TOTAL}</dd></div>
        <div class="stats__item"><dt>Kategória</dt><dd>10</dd></div>
      </dl>
    </div>
  </section>

  <div class="wrap">
    <div class="feature-strip" aria-label="Az SCP-ITEM szekció jellemzői">
      <div class="feature">
        <span class="feature__num">01</span>
        <div><strong>Csak pozitív</strong><span>Minden dosszié jótékony, segítő, horror nélküli hangvételű.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">02</span>
        <div><strong>Tárgy + hatás + használat</strong><span>Kategória, pozitív hatás, használati útmutató, eredet és idézet.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">03</span>
        <div><strong>Külön azonosítók</strong><span>Az SCP-ITEM sorozat nem keveredik a numerikus SCP-, SCP-DEVIL- vagy SCP-PC-kódokkal.</span></div>
      </div>
    </div>
  </div>

  <section class="archive wrap" id="jegyzek" aria-labelledby="item-jegyzek-cim">
    <div class="section-head">
      <div>
        <p class="eyebrow">01 / SCP-ITEM JEGYZÉK</p>
        <h2 id="item-jegyzek-cim">A teljes dossziék</h2>
      </div>
      <p class="section-head__note">Itt a 100 teljes dosszié látható. A 9900 egyszerű tárgy külön katalógusban van: <a class="meta-link" href="../item-10k/index.html">SCP-ITEM-10K →</a> A kártyák teljes felülete kattintható.</p>
    </div>

    <div class="toolbar">
      <div class="searchbox">
        <svg class="searchbox__icon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"></circle><path d="m16 16 4.2 4.2"></path></svg>
        <label class="sr-only" for="item-search">Keresés az SCP-ITEM archívumban</label>
        <input id="item-search" type="search" placeholder="Keresés névre, kategóriára, hatásra…" autocomplete="off" spellcheck="false" data-item-search>
        <kbd class="searchbox__key" aria-hidden="true">/</kbd>
      </div>
      <div class="chips" role="group" aria-label="Szűrés veszélyességi osztály szerint">
        {"".join(chips)}
      </div>
    </div>

    <div class="results-line">
      <p aria-live="polite"><strong data-item-count>{ITEM_FULL_TOTAL}</strong> teljes dosszié megjelenítve</p>
      <button class="text-button" type="button" data-item-reset hidden>Szűrők törlése</button>
    </div>

    <div class="card-grid" data-item-grid>
      {cards}
    </div>

    <div class="empty-state" data-item-empty hidden>
      <span class="empty-state__code" aria-hidden="true">0 / {ITEM_FULL_TOTAL:03d}</span>
      <h3>Nincs találat</h3>
      <p>Próbálj másik nevet, kategóriát, hatást vagy veszélyességi osztályt.</p>
      <button class="button button--ghost button--small" type="button" data-item-reset>Összes tárgy megjelenítése</button>
    </div>

    <p class="franchise-note">{esc(ITEM_SITE['meta']['disclaimer'])}</p>
  </section>
</main>"""

    return shell(
        title=f"SCP-ITEM – {ITEM_TOTAL} jótékony tárgy // {SITE['meta']['title']}",
        description=ITEM_SITE["meta"]["subtitle"],
        prefix="../",
        body=body,
        page_class="page-item-index",
        active_nav="item",
        extra_scripts=("item.js",),
    )


def build_item_simple_index() -> str:
    cards = []
    for index, item in enumerate(ITEM_SIMPLE):
        search = " ".join(
            [
                item["code"],
                item["name"],
                item.get("alias", ""),
                item.get("category", ""),
                item.get("effect", ""),
                item["danger_class"],
                item["status"],
            ]
        )
        cards.append(
            f"""
      <article class="simple-card" id="{esc(item['slug'])}" data-item10k-card data-class="{esc(item['danger_class'])}" data-search="{esc(search)}" style="--i:{index % 12}">
        <span class="simple-card__top">
          <span class="simple-card__id">{esc(item['code'])}</span>
          <span class="simple-card__class simple-card__class--{item['danger_class'].lower()}">{esc(item['danger_class'])}</span>
        </span>
        <h3 class="simple-card__title">{esc(item['name'])}</h3>
        <p class="simple-card__category">{esc(item.get('category', ''))} · {esc(item['status'])}</p>
        <p class="simple-card__summary">{esc(item.get('effect', ''))}</p>
        <p class="simple-card__containment">{esc(item.get('usage', ''))}</p>
      </article>"""
        )
    class_counts = {
        name: sum(1 for item in ITEM_SIMPLE if item["danger_class"] == name)
        for name in ITEM_CLASSES
    }
    chips = [
        f'<button class="chip is-active" type="button" data-item10k-filter="all" aria-pressed="true">Mind <span>{ITEM_SIMPLE_TOTAL}</span></button>'
    ]
    for name in ITEM_CLASSES:
        chips.append(
            f'<button class="chip" type="button" data-item10k-filter="{name}" aria-pressed="false">{name.upper()} <span>{class_counts[name]}</span></button>'
        )

    body = f"""
<main id="tartalom">
  <section class="hero">
    <div class="wrap hero__inner">
      <p class="kicker"><img class="kicker__logo" src="../assets/scp-logo.svg" alt=""><span class="kicker__line" aria-hidden="true"></span>BELSŐ ARCHÍVUM<span class="kicker__sep">/</span>SCP-ITEM-10K</p>
      <h1 class="hero__title">Tízezer<br> <span>jó tárgy.</span></h1>
      <p class="hero__lead">A 101–10000 közötti SCP-ITEM katalógus rövid, kereshető bejegyzésekkel. A 100 teljes dosszié a külön SCP-ITEM szekcióban marad.</p>
      <div class="hero__actions">
        <a class="button button--primary" href="#katalogus">Katalógus megnyitása <span aria-hidden="true">↓</span></a>
        <a class="button button--ghost" href="../item/index.html">Teljes SCP-ITEM dossziék <span aria-hidden="true">→</span></a>
      </div>
      <dl class="stats">
        <div class="stats__item"><dt>Egyszerű tárgy</dt><dd>{ITEM_SIMPLE_TOTAL}</dd></div>
        <div class="stats__item"><dt>Teljes dosszié</dt><dd>{ITEM_FULL_TOTAL}</dd></div>
        <div class="stats__item"><dt>Összes</dt><dd>{ITEM_TOTAL}</dd></div>
        <div class="stats__item"><dt>Kategória</dt><dd>10</dd></div>
      </dl>
    </div>
  </section>

  <div class="wrap">
    <div class="feature-strip" aria-label="Az SCP-ITEM-10K jellemzői">
      <div class="feature"><span class="feature__num">01</span><div><strong>9900 egyszerű tárgy</strong><span>SCP-ITEM-101 – SCP-ITEM-10000.</span></div></div>
      <div class="feature"><span class="feature__num">02</span><div><strong>Kereshető katalógus</strong><span>Kód, név, kategória, hatás és veszélyességi osztály szerint.</span></div></div>
      <div class="feature"><span class="feature__num">03</span><div><strong>100 teljes dosszié</strong><span>A klasszikus SCP-ITEM-oldalak változatlanok.</span></div></div>
    </div>
  </div>

  <section class="archive wrap" id="katalogus" aria-labelledby="item10k-cim">
    <div class="section-head">
      <div><p class="eyebrow">01 / SCP-ITEM-10K KATALÓGUS</p><h2 id="item10k-cim">Egyszerű tárgyak</h2></div>
      <p class="section-head__note">Keress kódra, névre, kategóriára, hatásra vagy osztályra. A kártyák nem nyitnak külön oldalt.</p>
    </div>
    <div class="toolbar">
      <div class="searchbox">
        <svg class="searchbox__icon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"></circle><path d="m16 16 4.2 4.2"></path></svg>
        <label class="sr-only" for="item10k-search">Keresés az SCP-ITEM-10K katalógusban</label>
        <input id="item10k-search" type="search" placeholder="Keresés kódra, névre, kategóriára…" autocomplete="off" spellcheck="false" data-item10k-search>
        <kbd class="searchbox__key" aria-hidden="true">/</kbd>
      </div>
      <div class="chips" role="group" aria-label="Szűrés veszélyességi osztály szerint">{"".join(chips)}</div>
    </div>
    <div class="results-line">
      <p aria-live="polite"><strong data-item10k-count>{ITEM_SIMPLE_TOTAL}</strong> egyszerű tárgy megjelenítve</p>
      <button class="text-button" type="button" data-item10k-reset hidden>Szűrők törlése</button>
    </div>
    <div class="scp7k-grid" data-item10k-grid>{"".join(cards)}</div>
    <div class="empty-state" data-item10k-empty hidden>
      <span class="empty-state__code" aria-hidden="true">0 / {ITEM_SIMPLE_TOTAL}</span>
      <h3>Nincs találat</h3>
      <p>Próbálj másik kódot, nevet, kategóriát, hatást vagy osztályt.</p>
      <button class="button button--ghost button--small" type="button" data-item10k-reset>Összes egyszerű tárgy megjelenítése</button>
    </div>
    <p class="franchise-note">{esc(ITEM_SITE['meta']['disclaimer'])}</p>
  </section>
</main>"""

    return shell(
        title=f"SCP-ITEM-10K – {ITEM_SIMPLE_TOTAL} egyszerű tárgy // {SITE['meta']['title']}",
        description="9900 egyszerű SCP-ITEM katalógusbejegyzés a 100 teljes dosszié mellett.",
        prefix="../",
        body=body,
        page_class="page-item-10k-index",
        active_nav="item",
        extra_scripts=("item10k.js",),
    )


def item_pager(item: dict) -> str:
    index = ITEM_FULL.index(item)
    previous = ITEM_FULL[index - 1] if index > 0 else None
    following = ITEM_FULL[index + 1] if index < ITEM_FULL_TOTAL - 1 else None

    if previous:
        left = f"""
        <a class="pager__link" href="{previous['slug']}.html">
          <span class="pager__dir">← Előző tárgy</span>
          <span class="pager__id">{esc(previous['code'])}</span>
          <span class="pager__title">{esc(previous['name'])}</span>
        </a>"""
    else:
        left = """
        <a class="pager__link pager__link--archive" href="index.html">
          <span class="pager__dir">← SCP-ITEM</span>
          <span class="pager__id">Jegyzék</span>
          <span class="pager__title">Vissza az összes tárgyhoz</span>
        </a>"""

    if following:
        right = f"""
        <a class="pager__link pager__link--next" href="{following['slug']}.html">
          <span class="pager__dir">Következő tárgy →</span>
          <span class="pager__id">{esc(following['code'])}</span>
          <span class="pager__title">{esc(following['name'])}</span>
        </a>"""
    else:
        right = """
        <a class="pager__link pager__link--next pager__link--archive" href="index.html">
          <span class="pager__dir">SCP-ITEM →</span>
          <span class="pager__id">Jegyzék</span>
          <span class="pager__title">Vissza az összes tárgyhoz</span>
        </a>"""

    return f'<nav class="pager" aria-label="Előző és következő SCP-ITEM">{left}{right}</nav>'


def item_map(item: dict) -> str:
    groups = []
    for danger_class in ITEM_CLASSES:
        relatives = [
            entry for entry in ITEM_FULL if entry["danger_class"] == danger_class
        ]
        links = []
        for entry in relatives:
            if entry["code"] == item["code"]:
                links.append(
                    f'<a class="map__item is-current" href="{entry["slug"]}.html" '
                    f'aria-current="page">{esc(entry["code"])}</a>'
                )
            else:
                links.append(
                    f'<a class="map__item" href="{entry["slug"]}.html" '
                    f'title="{esc(entry["name"])}">{esc(entry["code"])}</a>'
                )
        groups.append(
            f'<div class="map-group">'
            f'<p class="map-group__label">{danger_class.upper()} <span>/ {len(relatives)} TÁRGY</span></p>'
            f'<div class="map-grid">{"".join(links)}</div>'
            f"</div>"
        )

    return f"""
<section class="archive-map wrap" aria-labelledby="item-terkep-cim">
  <div class="section-head section-head--compact">
    <div>
      <p class="eyebrow">02 / VESZÉLYESSÉGI OSZTÁLYOK</p>
      <h2 id="item-terkep-cim">Minden SCP-ITEM</h2>
    </div>
    <p class="section-head__note">A 100 teljes dosszié térképe. A 9900 egyszerű tárgy: <a class="meta-link" href="../item-10k/index.html">SCP-ITEM-10K →</a></p>
  </div>
  <div class="map-groups">
    {"".join(groups)}
  </div>
</section>"""


def build_item_detail(item: dict) -> str:
    paragraphs = "".join(
        f"<p>{esc(paragraph)}</p>" for paragraph in item["description"][1:]
    )
    benefits = "".join(
        f"<li>{esc(entry)}</li>" for entry in item["benefits"]
    )
    instructions = "".join(
        f"<li>{esc(entry)}</li>" for entry in item["instructions"]
    )
    notes = "".join(f"<li>{esc(entry)}</li>" for entry in item["notes"])
    related = "".join(
        f'<li><a class="ref-link" href="{ITEM_BY_CODE[ref]["slug"]}.html">'
        f'<span class="ref-link__id">{esc(ref)}</span>'
        f'<span class="ref-link__title">{esc(ITEM_BY_CODE[ref]["name"])}</span>'
        f'<span class="ref-link__arrow" aria-hidden="true">→</span></a></li>'
        for ref in item.get("related", [])
        if ref in ITEM_BY_CODE
    )
    if not related:
        related = '<p class="side-empty">Nincs kapcsolódó tárgy.</p>'

    body = f"""
<main id="tartalom">
  <div class="doc-chrome wrap">
    <nav class="breadcrumb" aria-label="Morzsamenü">
      <a href="../index.html">Archívum</a>
      <span class="breadcrumb__sep" aria-hidden="true">/</span>
      <a href="index.html">SCP-ITEM</a>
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
      <p class="doc-kicker"><img class="doc-kicker__logo" src="../assets/scp-logo.svg" alt="">SCP-ITEM<span class="doc-kicker__sep">/</span>JÓTÉKONY TÁRGYAK</p>
      <div class="doc-heading">
        <span class="doc-id">{esc(item['code'])}</span>
        <h1>{esc(item['name'])}</h1>
      </div>
      <dl class="doc-meta">
        <div><dt>Kód</dt><dd>{esc(item['code'])}</dd></div>
        <div><dt>Veszélyességi osztály</dt><dd><span class="danger-pill danger-pill--{item['danger_class'].lower()}">{esc(item['danger_class'])}</span></dd></div>
        <div><dt>Kategória</dt><dd>{esc(item['category'])}</dd></div>
        <div><dt>Státusz</dt><dd>{esc(item['status'])}</dd></div>
      </dl>
    </header>

    <div class="doc-layout">
      <div class="doc-layout__main">
        <section class="panel prose" aria-labelledby="item-dosszie-cim">
          <div class="panel-head">
            <span class="panel-head__num">01</span>
            <h2 id="item-dosszie-cim">Dosszié</h2>
            <span class="panel-head__rule" aria-hidden="true"></span>
          </div>
          <p class="doc-lead">{esc(item['description'][0])}</p>
          {paragraphs}
          <div class="mtf-subsection">
            <h3>Pozitív hatás</h3>
            <p>{esc(item['effect'])}</p>
            <ul class="doc-list">{benefits}</ul>
          </div>
          <div class="mtf-subsection">
            <h3>Használati útmutató</h3>
            <p>{esc(item['usage'])}</p>
            <ul class="doc-list">{instructions}</ul>
          </div>
          <div class="mtf-subsection">
            <h3>Származás és megjegyzések</h3>
            <p>{esc(item['origin'])}</p>
            <ul class="doc-list">{notes}</ul>
          </div>
          <p class="franchise-note">{esc(ITEM_SITE['meta']['disclaimer'])}</p>
        </section>

        {item_pager(item)}
      </div>

      <aside class="doc-side" aria-label="Az SCP-ITEM adatai">
        <section class="panel side-panel">
          <div class="panel-head">
            <span class="panel-head__num">02</span>
            <h2>Adatok</h2>
          </div>
          <dl class="detail-list">
            <div><dt>Kód</dt><dd>{esc(item['code'])}</dd></div>
            <div><dt>Osztály</dt><dd>{esc(item['danger_class'])}</dd></div>
            <div><dt>Kategória</dt><dd>{esc(item['category'])}</dd></div>
            <div><dt>Státusz</dt><dd>{esc(item['status'])}</dd></div>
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
            <h2>Kapcsolódó tárgyak</h2>
          </div>
          <ul class="ref-list">{related}</ul>
        </section>
      </aside>
    </div>
  </article>

  {item_map(item)}
</main>"""

    return shell(
        title=f"{item['code']} – {item['name']} // {ITEM_SITE['meta']['title']}",
        description=f"{item['code']} – {item['name']}. {item['effect']} {item['usage']}",
        prefix="../",
        body=body,
        page_class="page-item-detail",
        active_nav="item",
    )


def section_search_blob(item: dict) -> str:
    return " ".join(
        [
            item["code"],
            item["name"],
            item.get("alias", ""),
            item.get("category", ""),
            item.get("effect", ""),
            item.get("usage", ""),
            item.get("origin", ""),
            item.get("quote", ""),
            item.get("utterance", ""),
            item.get("translation", ""),
            item.get("gu_rank", ""),
            item.get("gu_path", ""),
            item.get("gu_chapter", ""),
            item.get("rc_type", ""),
            item.get("threat_rating", ""),
            item.get("danger_class", ""),
            item.get("status", ""),
            *[str(paragraph) for paragraph in item.get("description", [])],
            *[str(entry) for entry in item.get("benefits", [])],
            *[str(entry) for entry in item.get("instructions", [])],
            *[str(entry) for entry in item.get("notes", [])],
        ]
    )


def section_card(item: dict, index: int, key: str) -> str:
    cfg = SECTION_CONFIGS[key]
    excerpt_key = cfg.get("card_excerpt", "effect")
    excerpt = esc(item.get(excerpt_key, item.get("effect", "")))
    return f"""
      <a class="card" href="{item['slug']}.html" data-{key}-card data-class="{esc(item['danger_class'])}" data-search="{esc(section_search_blob(item))}" aria-label="{esc(item['code'])} – {esc(item['name'])} dosszié megnyitása" style="--i:{index % 12}">
        <span class="card__top">
          <span class="card__id">{esc(item['code'])}</span>
          <span class="card__series">{esc(item['danger_class'].upper())}</span>
        </span>
        <h3 class="card__title">{esc(item['name'])}</h3>
        <span class="card__excerpt">{excerpt}</span>
        <span class="card__cta">Dosszié megnyitása <span class="card__arrow" aria-hidden="true">→</span></span>
      </a>"""


def build_section_index(key: str) -> str:
    cfg = SECTION_CONFIGS[key]
    entries = cfg["entries"]
    total = cfg["total"]
    cards = "".join(section_card(item, index, key) for index, item in enumerate(entries))
    class_counts = {
        danger_class: sum(1 for item in entries if item["danger_class"] == danger_class)
        for danger_class in cfg["classes"]
    }
    chips = [
        f'<button class="chip is-active" type="button" data-{key}-filter="all" aria-pressed="true">Mind <span>{total}</span></button>'
    ]
    for danger_class in cfg["classes"]:
        chips.append(
            f'<button class="chip" type="button" data-{key}-filter="{danger_class}" aria-pressed="false">{danger_class.upper()} <span>{class_counts[danger_class]}</span></button>'
        )

    glyph_panel = ""
    if cfg.get("glyph_sample"):
        glyph_panel = f"""
  <div class="wrap">
    <div class="glyph-panel" aria-label="A(z) {cfg['label']} glyph-nyelv">
      <p class="eyebrow">AZ INTERDIMIDRI NYELVE</p>
      <p class="glyph-sample">{esc(cfg['glyph_sample'])}</p>
      <p>{cfg['glyph_note']}</p>
      <p class="glyph-alphabet">Jelek: <code>{esc(cfg['glyph_alphabet'])}</code></p>
    </div>
  </div>"""

    map_button = ""
    if cfg.get("map_button"):
        map_button = '<a class="button button--ghost" href="map.html">Random térkép <span aria-hidden="true">→</span></a>'

    body = f"""
<main id="tartalom">
  <section class="hero">
    <div class="wrap hero__inner">
      <p class="kicker"><img class="kicker__logo" src="../assets/scp-logo.svg" alt=""><span class="kicker__line" aria-hidden="true"></span>BELSŐ ARCHÍVUM<span class="kicker__sep">/</span>{cfg['label']}</p>
      <h1 class="hero__title">{cfg['hero_title']}</h1>
      <p class="hero__lead">{esc(cfg['site']['meta']['subtitle'])} {cfg['hero_lead']}</p>
      <div class="hero__actions">
        <a class="button button--primary" href="#jegyzek">Dossziék megnyitása <span aria-hidden="true">↓</span></a>
        {map_button}
        <a class="button button--ghost" href="../index.html">Vissza az SCP-archívumhoz <span aria-hidden="true">→</span></a>
      </div>
      <dl class="stats">
        <div class="stats__item"><dt>Dosszié</dt><dd>{total:02d}</dd></div>
        <div class="stats__item"><dt>Osztály</dt><dd>{len(cfg['classes']):02d}</dd></div>
        <div class="stats__item"><dt>Oldal</dt><dd>{total:02d}</dd></div>
        <div class="stats__item"><dt>{cfg['stats4_label']}</dt><dd>{cfg['stats4_value']}</dd></div>
      </dl>
    </div>
  </section>

  <div class="wrap">
    <div class="feature-strip" aria-label="A(z) {cfg['label']} szekció jellemzői">
      <div class="feature">
        <span class="feature__num">01</span>
        <div><strong>{cfg['feature1'][0]}</strong><span>{cfg['feature1'][1]}</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">02</span>
        <div><strong>{cfg['feature2'][0]}</strong><span>{cfg['feature2'][1]}</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">03</span>
        <div><strong>{cfg['feature3'][0]}</strong><span>{cfg['feature3'][1]}</span></div>
      </div>
    </div>
  </div>
  {glyph_panel}

  <section class="archive wrap" id="jegyzek" aria-labelledby="{key}-jegyzek-cim">
    <div class="section-head">
      <div>
        <p class="eyebrow">{cfg['eyebrow']}</p>
        <h2 id="{key}-jegyzek-cim">{cfg['section_title']}</h2>
      </div>
      <p class="section-head__note">{cfg['section_note']}</p>
    </div>

    <div class="toolbar">
      <div class="searchbox">
        <svg class="searchbox__icon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"></circle><path d="m16 16 4.2 4.2"></path></svg>
        <label class="sr-only" for="{key}-search">{cfg['search_label']}</label>
        <input id="{key}-search" type="search" placeholder="{cfg['search_placeholder']}" autocomplete="off" spellcheck="false" data-{key}-search>
        <kbd class="searchbox__key" aria-hidden="true">/</kbd>
      </div>
      <div class="chips" role="group" aria-label="Szűrés veszélyességi osztály szerint">
        {"".join(chips)}
      </div>
    </div>

    <div class="results-line">
      <p aria-live="polite"><strong data-{key}-count>{total}</strong> {cfg['result_word']} megjelenítve</p>
      <button class="text-button" type="button" data-{key}-reset hidden>Szűrők törlése</button>
    </div>

    <div class="card-grid" data-{key}-grid>
      {cards}
    </div>

    <div class="empty-state" data-{key}-empty hidden>
      <span class="empty-state__code" aria-hidden="true">0 / {total:03d}</span>
      <h3>Nincs találat</h3>
      <p>{cfg['empty_hint']}</p>
      <button class="button button--ghost button--small" type="button" data-{key}-reset>Összes {cfg['empty_word']} megjelenítése</button>
    </div>

    <p class="franchise-note">{esc(cfg['site']['meta']['disclaimer'])}</p>
  </section>
</main>"""

    return shell(
        title=f"{cfg['title']} // {SITE['meta']['title']}",
        description=cfg["site"]["meta"]["subtitle"],
        prefix="../",
        body=body,
        page_class=cfg["page_index"],
        active_nav=cfg["nav"],
        extra_scripts=(cfg["script"],),
    )


def section_pager(key: str, item: dict) -> str:
    cfg = SECTION_CONFIGS[key]
    entries = cfg["entries"]
    total = cfg["total"]
    index = entries.index(item)
    previous = entries[index - 1] if index > 0 else None
    following = entries[index + 1] if index < total - 1 else None

    if previous:
        left = f"""
        <a class="pager__link" href="{previous['slug']}.html">
          <span class="pager__dir">← {cfg['pager_prev']}</span>
          <span class="pager__id">{esc(previous['code'])}</span>
          <span class="pager__title">{esc(previous['name'])}</span>
        </a>"""
    else:
        left = f"""
        <a class="pager__link pager__link--archive" href="index.html">
          <span class="pager__dir">← {cfg['label']}</span>
          <span class="pager__id">Jegyzék</span>
          <span class="pager__title">{cfg['pager_archive']}</span>
        </a>"""

    if following:
        right = f"""
        <a class="pager__link pager__link--next" href="{following['slug']}.html">
          <span class="pager__dir">{cfg['pager_next']} →</span>
          <span class="pager__id">{esc(following['code'])}</span>
          <span class="pager__title">{esc(following['name'])}</span>
        </a>"""
    else:
        right = f"""
        <a class="pager__link pager__link--next pager__link--archive" href="index.html">
          <span class="pager__dir">{cfg['label']} →</span>
          <span class="pager__id">Jegyzék</span>
          <span class="pager__title">{cfg['pager_archive']}</span>
        </a>"""

    return f'<nav class="pager" aria-label="Előző és következő {cfg["label"]}">{left}{right}</nav>'


def section_map(key: str, item: dict) -> str:
    cfg = SECTION_CONFIGS[key]
    entries = cfg["entries"]
    groups = []
    for danger_class in cfg["classes"]:
        relatives = [entry for entry in entries if entry["danger_class"] == danger_class]
        links = []
        for entry in relatives:
            if entry["code"] == item["code"]:
                links.append(
                    f'<a class="map__item is-current" href="{entry["slug"]}.html" '
                    f'aria-current="page">{esc(entry["code"])}</a>'
                )
            else:
                links.append(
                    f'<a class="map__item" href="{entry["slug"]}.html" '
                    f'title="{esc(entry["name"])}">{esc(entry["code"])}</a>'
                )
        groups.append(
            f'<div class="map-group">'
            f'<p class="map-group__label">{danger_class.upper()} <span>/ {len(relatives)} DOSSZIÉ</span></p>'
            f'<div class="map-grid">{"".join(links)}</div>'
            f"</div>"
        )

    return f"""
<section class="archive-map wrap" aria-labelledby="{key}-terkep-cim">
  <div class="section-head section-head--compact">
    <div>
      <p class="eyebrow">02 / VESZÉLYESSÉGI OSZTÁLYOK</p>
      <h2 id="{key}-terkep-cim">{cfg['map_title']}</h2>
    </div>
    <p class="section-head__note">{cfg['map_note']}</p>
  </div>
  <div class="map-groups">
    {"".join(groups)}
  </div>
</section>"""


def build_section_detail(key: str, item: dict) -> str:
    cfg = SECTION_CONFIGS[key]
    paragraphs = "".join(
        f"<p>{esc(paragraph)}</p>" for paragraph in item["description"][1:]
    )
    benefits = "".join(f"<li>{esc(entry)}</li>" for entry in item["benefits"])
    instructions = "".join(f"<li>{esc(entry)}</li>" for entry in item["instructions"])
    notes = "".join(f"<li>{esc(entry)}</li>" for entry in item["notes"])
    related = "".join(
        f'<li><a class="ref-link" href="{cfg["by_code"][ref]["slug"]}.html">'
        f'<span class="ref-link__id">{esc(ref)}</span>'
        f'<span class="ref-link__title">{esc(cfg["by_code"][ref]["name"])}</span>'
        f'<span class="ref-link__arrow" aria-hidden="true">→</span></a></li>'
        for ref in item.get("related", [])
        if ref in cfg["by_code"]
    )
    if not related:
        related = '<p class="side-empty">Nincs kapcsolódó dosszié.</p>'
    map_block = section_map(key, item) if cfg.get("show_map", True) else ""

    utterance_block = ""
    if cfg.get("show_utterance") and item.get("utterance"):
        utterance_block = f"""
          <div class="mtf-subsection">
            <h3>Beszéd / Utterance</h3>
            <p class="glyph-speech">{esc(item['utterance'])}</p>
            <p><em>Fordítás / Translation:</em> {esc(item.get('translation', ''))}</p>
          </div>"""

    body = f"""
<main id="tartalom">
  <div class="doc-chrome wrap">
    <nav class="breadcrumb" aria-label="Morzsamenü">
      <a href="../index.html">Archívum</a>
      <span class="breadcrumb__sep" aria-hidden="true">/</span>
      <a href="index.html">{cfg['label']}</a>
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
      <p class="doc-kicker"><img class="doc-kicker__logo" src="../assets/scp-logo.svg" alt="">{cfg['doc_kicker']}</p>
      <div class="doc-heading">
        <span class="doc-id">{esc(item['code'])}</span>
        <h1>{esc(item['name'])}</h1>
      </div>
      <dl class="doc-meta">
        <div><dt>Kód</dt><dd>{esc(item['code'])}</dd></div>
        <div><dt>Veszélyességi osztály</dt><dd><span class="danger-pill danger-pill--{item['danger_class'].lower()}">{esc(item['danger_class'])}</span></dd></div>
        <div><dt>{cfg['doc_meta_category']}</dt><dd>{esc(item['category'])}</dd></div>
        <div><dt>Státusz</dt><dd>{esc(item['status'])}</dd></div>
      </dl>
    </header>

    <div class="doc-layout">
      <div class="doc-layout__main">
        <section class="panel prose" aria-labelledby="{key}-dosszie-cim">
          <div class="panel-head">
            <span class="panel-head__num">01</span>
            <h2 id="{key}-dosszie-cim">Dosszié</h2>
            <span class="panel-head__rule" aria-hidden="true"></span>
          </div>
          <p class="doc-lead">{esc(item['description'][0])}</p>
          {paragraphs}
          {utterance_block}
          <div class="mtf-subsection">
            <h3>{cfg['effect_title']}</h3>
            <p>{esc(item['effect'])}</p>
            <ul class="doc-list">{benefits}</ul>
          </div>
          <div class="mtf-subsection">
            <h3>{cfg['usage_title']}</h3>
            <p>{esc(item['usage'])}</p>
            <ul class="doc-list">{instructions}</ul>
          </div>
          <div class="mtf-subsection">
            <h3>{cfg['notes_title']}</h3>
            <p>{esc(item['origin'])}</p>
            <ul class="doc-list">{notes}</ul>
          </div>
          <p class="franchise-note">{esc(cfg['site']['meta']['disclaimer'])}</p>
        </section>

        {section_pager(key, item)}
      </div>

      <aside class="doc-side" aria-label="{cfg['side_aria']}">
        <section class="panel side-panel">
          <div class="panel-head">
            <span class="panel-head__num">02</span>
            <h2>Adatok</h2>
          </div>
          <dl class="detail-list">
            <div><dt>Kód</dt><dd>{esc(item['code'])}</dd></div>
            <div><dt>Osztály</dt><dd>{esc(item['danger_class'])}</dd></div>
            <div><dt>{cfg['doc_meta_category']}</dt><dd>{esc(item['category'])}</dd></div>
            <div><dt>Státusz</dt><dd>{esc(item['status'])}</dd></div>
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
            <h2>{cfg['related_title']}</h2>
          </div>
          <ul class="ref-list">{related}</ul>
        </section>
      </aside>
    </div>
  </article>

  {map_block}
</main>"""

    return shell(
        title=f"{item['code']} – {item['name']} // {cfg['site']['meta']['title']}",
        description=f"{item['code']} – {item['name']}. {item['effect']} {item['usage']}",
        prefix="../",
        body=body,
        page_class=cfg["page_detail"],
        active_nav=cfg["nav"],
    )


def build_gates_index() -> str:
    return build_section_index("gates")


def build_gates_detail(item: dict) -> str:
    return build_section_detail("gates", item)


def build_anomaly_index() -> str:
    return build_section_index("anomaly")


def build_anomaly_detail(item: dict) -> str:
    return build_section_detail("anomaly", item)


def build_gu_index() -> str:
    return build_section_index("gu")


def build_gu_detail(item: dict) -> str:
    return build_section_detail("gu", item)


def build_ghoul_index() -> str:
    return build_section_index("ghoul")


def build_ghoul_detail(item: dict) -> str:
    return build_section_detail("ghoul", item)


def build_sins_index() -> str:
    return build_section_index("sins")


def build_sins_detail(item: dict) -> str:
    return build_section_detail("sins", item)


def build_shadow_index() -> str:
    return build_section_index("shadow")


def build_shadow_detail(item: dict) -> str:
    return build_section_detail("shadow", item)


def library_card(book: dict, index: int) -> str:
    search = " ".join(
        [
            book["catalog"], book["title"], book["author"], str(book["year"]),
            book["category"], book["rarity"], book["status"], book["shelf"],
            book["blurb"],
        ]
    )
    return f"""
      <article class="book-card" data-library-card data-category="{esc(book['category_key'])}" data-search="{esc(search)}" style="--i:{index % 12}">
        <span class="book-card__top">
          <span class="book-card__catalog">{esc(book['catalog'])}</span>
          <span class="book-card__year">{book['year']}</span>
        </span>
        <h3 class="book-card__title">{esc(book['title'])}</h3>
        <p class="book-card__author">{esc(book['author'])}</p>
        <p class="book-card__meta">{esc(book['category'])} · {esc(book['rarity'])} · {esc(book['status'])}</p>
        <p class="book-card__shelf">Jelzet: {esc(book['shelf'])}</p>
        <p class="book-card__blurb">{esc(book['blurb'])}</p>
      </article>"""


def build_library_index() -> str:
    cards = "".join(library_card(book, index) for index, book in enumerate(BOOKS))
    category_counts = {
        category: sum(1 for book in BOOKS if book["category"] == category)
        for category in LIBRARY_CATEGORIES
    }
    chips = [
        f'<button class="chip is-active" type="button" data-library-filter="all" aria-pressed="true">Mind <span>{LIBRARY_TOTAL}</span></button>'
    ]
    for category in LIBRARY_CATEGORIES:
        key = next(book["category_key"] for book in BOOKS if book["category"] == category)
        chips.append(
            f'<button class="chip" type="button" data-library-filter="{key}" aria-pressed="false">{esc(category)} <span>{category_counts[category]}</span></button>'
        )

    body = f"""
<main id="tartalom">
  <section class="hero">
    <div class="wrap hero__inner">
      <p class="kicker"><img class="kicker__logo" src="../assets/scp-logo.svg" alt=""><span class="kicker__line" aria-hidden="true"></span>BELSŐ ARCHÍVUM<span class="kicker__sep">/</span>ILLUMINATUS KÖNYVTÁR</p>
      <h1 class="hero__title">Az illuminatusok<br> <span>könyvtára.</span></h1>
      <p class="hero__lead">{esc(LIBRARY_SITE['meta']['subtitle'])} 1472 generált cím, szerző és katalógusadat egy külön, kereshető könyvtárban.</p>
      <div class="hero__actions">
        <a class="button button--primary" href="#katalogus">Katalógus megnyitása <span aria-hidden="true">↓</span></a>
        <a class="button button--ghost" href="../index.html">Vissza az SCP-archívumhoz <span aria-hidden="true">→</span></a>
      </div>
      <dl class="stats">
        <div class="stats__item"><dt>Kötet</dt><dd>{LIBRARY_TOTAL}</dd></div>
        <div class="stats__item"><dt>Kategória</dt><dd>{len(LIBRARY_CATEGORIES):02d}</dd></div>
        <div class="stats__item"><dt>Név</dt><dd>{LIBRARY_TOTAL}</dd></div>
        <div class="stats__item"><dt>Könyvtár</dt><dd>01</dd></div>
      </dl>
    </div>
  </section>

  <div class="wrap">
    <div class="feature-strip" aria-label="Az Illuminatus Könyvtár jellemzői">
      <div class="feature">
        <span class="feature__num">01</span>
        <div><strong>1472 névvel ellátott kötet</strong><span>Minden könyv külön címet, szerzőt és katalógusszámot kapott.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">02</span>
        <div><strong>Külön könyvtár</strong><span>Nem SCP-dossziék, hanem egy önálló, kereshető katalógus.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">03</span>
        <div><strong>Generált, fiktív anyag</strong><span>A címek, szerzők és adatok generáltak; nem valódi művek.</span></div>
      </div>
    </div>
  </div>

  <section class="archive wrap" id="katalogus" aria-labelledby="katalogus-cim">
    <div class="section-head">
      <div>
        <p class="eyebrow">01 / ILLUMINATUS KATALÓGUS</p>
        <h2 id="katalogus-cim">A könyvtár katalógusa</h2>
      </div>
      <p class="section-head__note">Keress címre, szerzőre, kategóriára, jelzetre vagy katalógusszámra. A kategóriák gombokkal szűrhetők.</p>
    </div>

    <div class="toolbar">
      <div class="searchbox">
        <svg class="searchbox__icon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"></circle><path d="m16 16 4.2 4.2"></path></svg>
        <label class="sr-only" for="library-search">Keresés az Illuminatus Könyvtárban</label>
        <input id="library-search" type="search" placeholder="Keresés címre, szerzőre, kategóriára…" autocomplete="off" spellcheck="false" data-library-search>
        <kbd class="searchbox__key" aria-hidden="true">/</kbd>
      </div>
      <div class="chips" role="group" aria-label="Szűrés kategória szerint">
        {"".join(chips)}
      </div>
    </div>

    <div class="results-line">
      <p aria-live="polite"><strong data-library-count>{LIBRARY_TOTAL}</strong> kötet megjelenítve</p>
      <button class="text-button" type="button" data-library-reset hidden>Szűrők törlése</button>
    </div>

    <div class="library-grid" data-library-grid>
      {cards}
    </div>

    <div class="empty-state" data-library-empty hidden>
      <span class="empty-state__code" aria-hidden="true">0 / {LIBRARY_TOTAL}</span>
      <h3>Nincs találat</h3>
      <p>Próbálj másik címet, szerzőt, kategóriát, jelzetet vagy katalógusszámot.</p>
      <button class="button button--ghost button--small" type="button" data-library-reset>Összes kötet megjelenítése</button>
    </div>

    <p class="franchise-note">{esc(LIBRARY_SITE['meta']['disclaimer'])}</p>
  </section>
</main>"""

    return shell(
        title=f"Illuminatus Könyvtár – {LIBRARY_TOTAL} kötet // {SITE['meta']['title']}",
        description=LIBRARY_SITE["meta"]["subtitle"],
        prefix="../",
        body=body,
        page_class="page-library-index",
        active_nav="library",
        extra_scripts=("library.js",),
    )


def build_levels_index() -> str:
    cards = []
    for level in LEVELS:
        paragraphs = "".join(f"<p>{esc(text)}</p>" for text in level["explanation"])
        cards.append(
            f"""
      <article class="level-card">
        <div class="level-card__top">
          <span class="level-card__rank">{level['rank']:02d}</span>
          <span class="level-card__tier">{esc(level['tier'])}</span>
        </div>
        <h3>{esc(level['name'])}</h3>
        <p class="level-card__summary">{esc(level['summary'])}</p>
        <div class="level-card__body">{paragraphs}</div>
        <dl class="detail-list">
          <div><dt>Tárolás</dt><dd>{esc(level['containment'])}</dd></div>
          <div><dt>Figyelmeztetés</dt><dd>{esc(level['warning'])}</dd></div>
          <div><dt>Példa</dt><dd>{esc(level['example'])}</dd></div>
        </dl>
      </article>"""
        )

    body = f"""
<main id="tartalom">
  <section class="hero">
    <div class="wrap hero__inner">
      <p class="kicker"><img class="kicker__logo" src="../assets/scp-logo.svg" alt=""><span class="kicker__line" aria-hidden="true"></span>BELSŐ ARCHÍVUM<span class="kicker__sep">/</span>KETER FELETTI SZINTEK</p>
      <h1 class="hero__title">Keter<br> <span>fölött.</span></h1>
      <p class="hero__lead">{esc(LEVELS_SITE['meta']['subtitle'])} – hat fiktív, egymásra épülő szint a Keter felett, külön magyarázattal, tárolási eljárással és példával.</p>
      <div class="hero__actions">
        <a class="button button--primary" href="#szintek">Szintek megnyitása <span aria-hidden="true">↓</span></a>
        <a class="button button--ghost" href="../index.html">Vissza az SCP-archívumhoz <span aria-hidden="true">→</span></a>
      </div>
      <dl class="stats">
        <div class="stats__item"><dt>Szint</dt><dd>{LEVELS_TOTAL:02d}</dd></div>
        <div class="stats__item"><dt>Legalsó</dt><dd>Fidra</dd></div>
        <div class="stats__item"><dt>Legfelső</dt><dd>Daria</dd></div>
        <div class="stats__item"><dt>Rendszer</dt><dd>Keter+</dd></div>
      </dl>
    </div>
  </section>

  <div class="wrap">
    <div class="feature-strip" aria-label="A Keter feletti szintek jellemzői">
      <div class="feature">
        <span class="feature__num">01</span>
        <div><strong>Hat szint</strong><span>Fidra, Didra, Sidra, Asidra, Kadria és Daria – a Keter felett.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">02</span>
        <div><strong>Külön magyarázat</strong><span>Minden szintnél definíció, tárolás, figyelmeztetés és példa.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">03</span>
        <div><strong>Fiktív taxonómia</strong><span>Nem hivatalos SCP-osztályok, hanem az archívum saját rendszere.</span></div>
      </div>
    </div>
  </div>

  <section class="archive wrap" id="szintek" aria-labelledby="szintek-cim">
    <div class="section-head">
      <div>
        <p class="eyebrow">01 / KETER FELETTI SZINTEK</p>
        <h2 id="szintek-cim">Fidra – Daria</h2>
      </div>
      <p class="section-head__note">A szintek alulról felfelé épülnek. Minden kártya külön magyarázatot, példát és vészjelzést tartalmaz.</p>
    </div>
    <div class="level-grid">
      {"".join(cards)}
    </div>
    <p class="franchise-note">{esc(LEVELS_SITE['meta']['disclaimer'])}</p>
  </section>
</main>"""

    return shell(
        title=f"Keter feletti szintek – Fidra–Daria // {SITE['meta']['title']}",
        description=LEVELS_SITE["meta"]["subtitle"],
        prefix="../",
        body=body,
        page_class="page-levels-index",
        active_nav="levels",
    )


def simple_card(item: dict, index: int) -> str:
    search = " ".join(
        [
            item["id"], item["title"], item["object_class"], item["category"],
            item["summary"], item["containment"], item["status"],
        ]
    )
    return f"""
      <article class="simple-card" data-scp7k-card data-class="{esc(item['object_class'])}" data-search="{esc(search)}" style="--i:{index % 12}">
        <span class="simple-card__top">
          <span class="simple-card__id">SCP-{esc(item['id'])}</span>
          <span class="simple-card__class simple-card__class--{item['object_class'].lower()}">{esc(item['object_class'])}</span>
        </span>
        <h3 class="simple-card__title">{esc(item['title'])}</h3>
        <p class="simple-card__category">{esc(item['category'])} · {esc(item['status'])}</p>
        <p class="simple-card__summary">{esc(item['summary'])}</p>
        <p class="simple-card__containment">{esc(item['containment'])}</p>
      </article>"""


def build_simple_index() -> str:
    cards = "".join(simple_card(item, index) for index, item in enumerate(SIMPLE_SCPS))
    class_counts = {
        name: sum(1 for item in SIMPLE_SCPS if item["object_class"] == name)
        for name in SIMPLE_CLASSES
    }
    chips = [
        f'<button class="chip is-active" type="button" data-scp7k-filter="all" aria-pressed="true">Mind <span>{SIMPLE_TOTAL}</span></button>'
    ]
    for name in SIMPLE_CLASSES:
        chips.append(
            f'<button class="chip" type="button" data-scp7k-filter="{name}" aria-pressed="false">{name.upper()} <span>{class_counts[name]}</span></button>'
        )

    body = f"""
<main id="tartalom">
  <section class="hero">
    <div class="wrap hero__inner">
      <p class="kicker"><img class="kicker__logo" src="../assets/scp-logo.svg" alt=""><span class="kicker__line" aria-hidden="true"></span>BELSŐ ARCHÍVUM<span class="kicker__sep">/</span>SCP-7K</p>
      <h1 class="hero__title">Hétezer<br> <span>SCP.</span></h1>
      <p class="hero__lead">{esc(SIMPLE_SITE['meta']['subtitle'])} A 3000 teljes dosszié mellett 4000 rövid, kereshető katalógusbejegyzés.</p>
      <div class="hero__actions">
        <a class="button button--primary" href="#katalogus">7K katalógus <span aria-hidden="true">↓</span></a>
        <a class="button button--ghost" href="../index.html">Vissza az SCP-archívumhoz <span aria-hidden="true">→</span></a>
      </div>
      <dl class="stats">
        <div class="stats__item"><dt>Teljes dosszié</dt><dd>{TOTAL}</dd></div>
        <div class="stats__item"><dt>Egyszerű SCP</dt><dd>{SIMPLE_TOTAL}</dd></div>
        <div class="stats__item"><dt>Összesen</dt><dd>{TOTAL + SIMPLE_TOTAL}</dd></div>
        <div class="stats__item"><dt>Osztály</dt><dd>{len(SIMPLE_CLASSES):02d}</dd></div>
      </dl>
    </div>
  </section>

  <div class="wrap">
    <div class="feature-strip" aria-label="Az SCP-7K katalógus jellemzői">
      <div class="feature">
        <span class="feature__num">01</span>
        <div><strong>4000 egyszerű SCP</strong><span>Azonosítók: SCP-3101 – SCP-7100.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">02</span>
        <div><strong>Nem teljes dossziék</strong><span>Rövid, kereshető katalógusbejegyzések, a teljes oldalak nélkül.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">03</span>
        <div><strong>Összesen 7000 SCP</strong><span>3000 teljes dosszié + 4000 egyszerű bejegyzés.</span></div>
      </div>
    </div>
  </div>

  <section class="archive wrap" id="katalogus" aria-labelledby="scp7k-cim">
    <div class="section-head">
      <div>
        <p class="eyebrow">01 / SCP-7K KATALÓGUS</p>
        <h2 id="scp7k-cim">Egyszerű SCP-k</h2>
      </div>
      <p class="section-head__note">Keress azonosítóra, címre, kategóriára vagy osztályra. A kártyák nem nyitnak külön oldalt.</p>
    </div>

    <div class="toolbar">
      <div class="searchbox">
        <svg class="searchbox__icon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"></circle><path d="m16 16 4.2 4.2"></path></svg>
        <label class="sr-only" for="scp7k-search">Keresés az SCP-7K katalógusban</label>
        <input id="scp7k-search" type="search" placeholder="Keresés azonosítóra, címre, osztályra…" autocomplete="off" spellcheck="false" data-scp7k-search>
        <kbd class="searchbox__key" aria-hidden="true">/</kbd>
      </div>
      <div class="chips" role="group" aria-label="Szűrés objektumosztály szerint">
        {"".join(chips)}
      </div>
    </div>

    <div class="results-line">
      <p aria-live="polite"><strong data-scp7k-count>{SIMPLE_TOTAL}</strong> egyszerű SCP megjelenítve</p>
      <button class="text-button" type="button" data-scp7k-reset hidden>Szűrők törlése</button>
    </div>

    <div class="scp7k-grid" data-scp7k-grid>
      {cards}
    </div>

    <div class="empty-state" data-scp7k-empty hidden>
      <span class="empty-state__code" aria-hidden="true">0 / {SIMPLE_TOTAL}</span>
      <h3>Nincs találat</h3>
      <p>Próbálj másik azonosítót, címet, kategóriát vagy osztályt.</p>
      <button class="button button--ghost button--small" type="button" data-scp7k-reset>Összes egyszerű SCP megjelenítése</button>
    </div>

    <p class="franchise-note">{esc(SIMPLE_SITE['meta']['disclaimer'])}</p>
  </section>
</main>"""

    return shell(
        title=f"SCP-7K – {SIMPLE_TOTAL} egyszerű SCP // {SITE['meta']['title']}",
        description=SIMPLE_SITE["meta"]["subtitle"],
        prefix="../",
        body=body,
        page_class="page-scp7k-index",
        active_nav="simple",
        extra_scripts=("scp7k.js",),
    )


def build_interdimidri_index() -> str:
    return build_section_index("interdimidri")


def build_interdimidri_detail(item: dict) -> str:
    return build_section_detail("interdimidri", item)


def build_interdimidri_map() -> str:
    meta = INTERDIMIDRI_MAP["meta"]
    cells = "".join(
        f'<a class="map-node map-node--{node["danger_class"].lower()}" '
        f'href="{node["id"].lower()}.html">'
        f'<span class="map-node__id">{esc(node["id"])}</span>'
        f'<span class="map-node__glyph">{esc(node["glyph"])}</span>'
        f'<span class="map-node__anomaly">{esc(node["anomaly"])}</span>'
        f"</a>"
        for node in INTERDIMIDRI_MAP_NODES
    )
    edge_rows = "".join(
        f"<li><code>{esc(edge['label'])}</code> · "
        f"{esc(edge['from'])} → {esc(edge['to'])}</li>"
        for edge in INTERDIMIDRI_MAP_EDGES[:24]
    )
    map_json = json.dumps(INTERDIMIDRI_MAP, ensure_ascii=False).replace("<", "\\u003c")
    body = f"""
<main id="tartalom">
  <section class="hero">
    <div class="wrap hero__inner">
      <p class="kicker"><img class="kicker__logo" src="../assets/scp-logo.svg" alt=""><span class="kicker__line" aria-hidden="true"></span>BELSŐ ARCHÍVUM<span class="kicker__sep">/</span>INTERDIMIDRI TÉRKÉP</p>
      <h1 class="hero__title">Rajzolt<br> <span>élő térkép.</span></h1>
      <p class="hero__lead">A 101–200-as Interdimidri-blokk 100 csomópontja és {len(INTERDIMIDRI_MAP_EDGES)} glyph-éle valódi canvas-ra rajzolva. Föléjük folyamatosan új, véletlen glyph-pontok érkeznek, majd elhalványulnak.</p>
      <div class="hero__actions">
        <a class="button button--primary" href="index.html">Vissza az Interdimidri-jegyzékhez <span aria-hidden="true">→</span></a>
        <a class="button button--ghost" href="../dimension/index.html">Dimenzió <span aria-hidden="true">→</span></a>
      </div>
      <dl class="stats">
        <div class="stats__item"><dt>Csomópont</dt><dd>{len(INTERDIMIDRI_MAP_NODES):03d}</dd></div>
        <div class="stats__item"><dt>Él</dt><dd>{len(INTERDIMIDRI_MAP_EDGES):03d}</dd></div>
        <div class="stats__item"><dt>Rács</dt><dd>{meta['width']}×{meta['height']}</dd></div>
        <div class="stats__item"><dt>Seed</dt><dd>{meta['seed']}</dd></div>
      </dl>
    </div>
  </section>

  <div class="wrap">
    <div class="feature-strip" aria-label="A térkép jellemzői">
      <div class="feature">
        <span class="feature__num">01</span>
        <div><strong>Valóban rajzolt</strong><span>Canvas-vonalak, körök és glyph-feliratok, nem csak CSS-rács.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">02</span>
        <div><strong>Mindig új pontok</strong><span>Másodpercenként random glyph-pont jelenik meg, kapcsolódik a legközelebbi csomóponthoz, majd elhalványul.</span></div>
      </div>
      <div class="feature">
        <span class="feature__num">03</span>
        <div><strong>Következő 100-as blokk</strong><span>A 101–200 dossziék erről a térképről származnak; a random pontok csak élő megjelenítésük.</span></div>
      </div>
    </div>
  </div>

  <section class="archive wrap" aria-labelledby="terkep-cim">
    <div class="section-head">
      <div>
        <p class="eyebrow">01 / INTERDIMIDRI LIVE MAP</p>
        <h2 id="terkep-cim">Élő random térkép</h2>
      </div>
      <p class="section-head__note">A színek a veszélyességi osztályt jelölik. Az alap 100 csomópont fix, a föléjük érkező pontok minden alkalommal újak.</p>
    </div>

    <div class="map-controls">
      <button class="button button--ghost button--small" type="button" id="map-pause">Szünet</button>
      <button class="button button--ghost button--small" type="button" id="map-clear">Pontok törlése</button>
      <span class="map-stat">Új random pontok: <strong id="map-random-count">0</strong></span>
      <span class="map-status" id="map-status" aria-live="polite">Az új random pontok folyamatosan jelennek meg.</span>
    </div>

    <div class="map-canvas-wrap">
      <canvas id="interdimidri-canvas" aria-label="Rajzolt Interdimidri térkép, animált random glyph-pontokkal">
        A böngésző nem támogatja a canvas elemet; az alábbi rács a 100 csomópontot listázza.
      </canvas>
    </div>

    <noscript>
      <div class="interdimidri-map interdimidri-map--fallback" style="--cols:{meta['width']}">
        {cells}
      </div>
    </noscript>

    <script type="application/json" id="interdimidri-map-data">{map_json}</script>

    <div class="mtf-subsection">
      <h3>Minta glyph-élek</h3>
      <ul class="doc-list">{edge_rows}</ul>
    </div>
    <p class="franchise-note">{esc(INTERDIMIDRI_SITE['meta']['disclaimer'])}</p>
  </section>
</main>"""

    return shell(
        title=f"Interdimidri rajzolt élő térkép // {SITE['meta']['title']}",
        description=INTERDIMIDRI_SITE["meta"]["subtitle"],
        prefix="../",
        body=body,
        page_class="page-interdimidri-map",
        active_nav="interdimidri",
        extra_scripts=("interdimidri-map.js",),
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
  <div class="wrap interdimidri-banner" aria-label="Fölérendelt Interdimidri szekció">
    <div>
      <p class="eyebrow">FÖLÉRENDELT SZEKCIÓ / A DIMENZIÓK FELETT</p>
      <strong>Interdimidri</strong>
      <p>200 glyph-nyelvű meta-dosszié és egy külön random anomália-térkép, amelyek <code>{esc(INTERDIMIDRI_SAMPLE)}</code> jelekkel szólalnak meg.</p>
    </div>
    <div class="interdimidri-banner__actions">
      <a class="button button--ghost button--small" href="../interdimidri/index.html">Interdimidri <span aria-hidden="true">→</span></a>
      <a class="button button--ghost button--small" href="../interdimidri/map.html">Random térkép <span aria-hidden="true">→</span></a>
    </div>
  </div>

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
    if len(ITEMS) != len({item["code"] for item in ITEMS}):
        raise SystemExit("Hiba: ismétlődő SCP-ITEM-kód a data/items.json fájlban.")
    if len(ITEMS) != len({item["slug"] for item in ITEMS}):
        raise SystemExit("Hiba: ismétlődő SCP-ITEM-slug a data/items.json fájlban.")
    item_codes = {item["code"] for item in ITEMS}
    if item_codes & (devil_codes | pc_codes):
        raise SystemExit("Hiba: az SCP-ITEM kódok átfednek más külön szekciókkal.")
    for item in ITEMS:
        for ref in item.get("related", []):
            if ref not in item_codes or ref == item["code"]:
                raise SystemExit(
                    f"Hiba: érvénytelen SCP-ITEM-hivatkozás: {item['code']} -> {ref}."
                )
    gates_codes = {item["code"] for item in GATES}
    if len(GATES) != len(gates_codes) or len(GATES) != len({item["slug"] for item in GATES}):
        raise SystemExit("Hiba: ismétlődő SCP-GATES-kód vagy -slug a data/gates.json fájlban.")
    anomaly_codes = {item["code"] for item in ANOMALIES}
    if len(ANOMALIES) != len(anomaly_codes) or len(ANOMALIES) != len({item["slug"] for item in ANOMALIES}):
        raise SystemExit("Hiba: ismétlődő SCP-ANOMALY-kód vagy -slug a data/anomalies.json fájlban.")
    interdimidri_codes = {item["code"] for item in INTERDIMIDRI}
    if len(INTERDIMIDRI) != len(interdimidri_codes) or len(INTERDIMIDRI) != len({item["slug"] for item in INTERDIMIDRI}):
        raise SystemExit("Hiba: ismétlődő SCP-INTERDIMIDRI-kód vagy -slug a data/interdimidri.json fájlban.")
    gu_codes = {item["code"] for item in GUS}
    if len(GUS) != len(gu_codes) or len(GUS) != len({item["slug"] for item in GUS}):
        raise SystemExit("Hiba: ismétlődő SCP-GU-kód vagy -slug a data/gu.json fájlban.")
    ghoul_codes = {item["code"] for item in GHOULS}
    if len(GHOULS) != len(ghoul_codes) or len(GHOULS) != len({item["slug"] for item in GHOULS}):
        raise SystemExit("Hiba: ismétlődő SCP-GHOUL-kód vagy -slug a data/ghouls.json fájlban.")
    sins_codes = {item["code"] for item in SINS}
    if len(SINS) != len(sins_codes) or len(SINS) != len({item["slug"] for item in SINS}):
        raise SystemExit("Hiba: ismétlődő SCP-SINS-kód vagy -slug a data/sins.json fájlban.")
    shadow_codes = {item["code"] for item in SHADOWS}
    if len(SHADOWS) != len(shadow_codes) or len(SHADOWS) != len({item["slug"] for item in SHADOWS}):
        raise SystemExit("Hiba: ismétlődő SCP-SHADOW-kód vagy -slug a data/shadow.json fájlban.")
    if len(BOOKS) != 1472 or len({book["title"] for book in BOOKS}) != 1472:
        raise SystemExit("Hiba: az Illuminatus Könyvtár nem 1472 egyedi címből áll.")
    if len({book["catalog"] for book in BOOKS}) != 1472:
        raise SystemExit("Hiba: ismétlődő katalógusszám az Illuminatus Könyvtárban.")
    if [level["name"] for level in LEVELS] != [
        "Fidra", "Didra", "Sidra", "Asidra", "Kadria", "Daria"
    ]:
        raise SystemExit("Hiba: a Keter feletti szintek sorrendje nem Fidra–Daria.")
    if len(SIMPLE_SCPS) != 4000 or len({item["id"] for item in SIMPLE_SCPS}) != 4000:
        raise SystemExit("Hiba: az SCP-7K katalógus nem 4000 egyedi azonosítóból áll.")
    if len({item["title"] for item in SIMPLE_SCPS}) != 4000:
        raise SystemExit("Hiba: ismétlődő SCP-7K cím a data/simple_scps.json fájlban.")
    all_section_codes = (
        devil_codes | pc_codes | item_codes | gates_codes | anomaly_codes
        | interdimidri_codes | gu_codes | ghoul_codes | sins_codes | shadow_codes
    )
    for codes, label in (
        (gates_codes, "SCP-GATES"),
        (anomaly_codes, "SCP-ANOMALY"),
        (interdimidri_codes, "SCP-INTERDIMIDRI"),
        (gu_codes, "SCP-GU"),
        (ghoul_codes, "SCP-GHOUL"),
        (sins_codes, "SCP-SINS"),
        (shadow_codes, "SCP-SHADOW"),
    ):
        if codes & (all_section_codes - codes):
            raise SystemExit(f"Hiba: a(z) {label} kódok átfednek más külön szekciókkal.")
    for entries, codes, label in (
        (GATES, gates_codes, "SCP-GATES"),
        (ANOMALIES, anomaly_codes, "SCP-ANOMALY"),
        (INTERDIMIDRI, interdimidri_codes, "SCP-INTERDIMIDRI"),
        (GUS, gu_codes, "SCP-GU"),
        (GHOULS, ghoul_codes, "SCP-GHOUL"),
        (SINS, sins_codes, "SCP-SINS"),
        (SHADOWS, shadow_codes, "SCP-SHADOW"),
    ):
        for item in entries:
            for ref in item.get("related", []):
                if ref not in codes or ref == item["code"]:
                    raise SystemExit(
                        f"Hiba: érvénytelen {label}-hivatkozás: {item['code']} -> {ref}."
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

    devil3k_dir = ROOT / "devil-3k"
    devil3k_dir.mkdir(exist_ok=True)
    for old in devil3k_dir.glob("*.html"):
        old.unlink()

    pc_dir = ROOT / "pc"
    pc_dir.mkdir(exist_ok=True)
    for old in pc_dir.glob("*.html"):
        old.unlink()

    item_dir = ROOT / "item"
    item_dir.mkdir(exist_ok=True)
    for old in item_dir.glob("*.html"):
        old.unlink()

    item10k_dir = ROOT / "item-10k"
    item10k_dir.mkdir(exist_ok=True)
    for old in item10k_dir.glob("*.html"):
        old.unlink()

    gates_dir = ROOT / "gates"
    gates_dir.mkdir(exist_ok=True)
    for old in gates_dir.glob("*.html"):
        old.unlink()

    anomaly_dir = ROOT / "anomaly"
    anomaly_dir.mkdir(exist_ok=True)
    for old in anomaly_dir.glob("*.html"):
        old.unlink()

    interdimidri_dir = ROOT / "interdimidri"
    interdimidri_dir.mkdir(exist_ok=True)
    for old in interdimidri_dir.glob("*.html"):
        old.unlink()

    gu_dir = ROOT / "gu"
    gu_dir.mkdir(exist_ok=True)
    for old in gu_dir.glob("*.html"):
        old.unlink()

    ghoul_dir = ROOT / "ghoul"
    ghoul_dir.mkdir(exist_ok=True)
    for old in ghoul_dir.glob("*.html"):
        old.unlink()

    sins_dir = ROOT / "sins"
    sins_dir.mkdir(exist_ok=True)
    for old in sins_dir.glob("*.html"):
        old.unlink()

    shadow_dir = ROOT / "shadow"
    shadow_dir.mkdir(exist_ok=True)
    for old in shadow_dir.glob("*.html"):
        old.unlink()

    library_dir = ROOT / "library"
    library_dir.mkdir(exist_ok=True)
    for old in library_dir.glob("*.html"):
        old.unlink()

    levels_dir = ROOT / "levels"
    levels_dir.mkdir(exist_ok=True)
    for old in levels_dir.glob("*.html"):
        old.unlink()

    simple_dir = ROOT / "scp-7k"
    simple_dir.mkdir(exist_ok=True)
    for old in simple_dir.glob("*.html"):
        old.unlink()

    council_dir = ROOT / "council"
    council_dir.mkdir(exist_ok=True)
    for old in council_dir.glob("*.html"):
        old.unlink()

    dimension_dir = ROOT / "dimension"
    dimension_dir.mkdir(exist_ok=True)
    for old in dimension_dir.glob("*.html"):
        old.unlink()

    terkep_dir = ROOT / "terkep"
    terkep_dir.mkdir(exist_ok=True)
    for old in terkep_dir.glob("*"):
        if old.is_file():
            old.unlink()

    world_map_markers, world_map_counts = build_world_map_markers()

    (ROOT / "index.html").write_text(build_index(), encoding="utf-8")
    (ROOT / "404.html").write_text(build_404(), encoding="utf-8")
    (terkep_dir / "index.html").write_text(
        build_world_map_index(world_map_markers, world_map_counts),
        encoding="utf-8",
    )
    (terkep_dir / "markers.json").write_text(
        json.dumps(
            build_world_map_payload(world_map_markers, world_map_counts),
            ensure_ascii=False,
            separators=(",", ":"),
        )
        + "\n",
        encoding="utf-8",
    )
    (terkep_dir / "map.svg").write_text(
        build_svg(world_map_counts), encoding="utf-8"
    )
    (mtf_dir / "index.html").write_text(build_mtf_index(), encoding="utf-8")
    (devil_dir / "index.html").write_text(build_devil_index(), encoding="utf-8")
    (devil3k_dir / "index.html").write_text(build_devil_simple_index(), encoding="utf-8")
    (pc_dir / "index.html").write_text(build_pc_index(), encoding="utf-8")
    (item_dir / "index.html").write_text(build_item_index(), encoding="utf-8")
    (item10k_dir / "index.html").write_text(build_item_simple_index(), encoding="utf-8")
    (gates_dir / "index.html").write_text(build_gates_index(), encoding="utf-8")
    (anomaly_dir / "index.html").write_text(build_anomaly_index(), encoding="utf-8")
    (gu_dir / "index.html").write_text(build_gu_index(), encoding="utf-8")
    (ghoul_dir / "index.html").write_text(build_ghoul_index(), encoding="utf-8")
    (sins_dir / "index.html").write_text(build_sins_index(), encoding="utf-8")
    (shadow_dir / "index.html").write_text(build_shadow_index(), encoding="utf-8")
    (library_dir / "index.html").write_text(build_library_index(), encoding="utf-8")
    (levels_dir / "index.html").write_text(build_levels_index(), encoding="utf-8")
    (simple_dir / "index.html").write_text(build_simple_index(), encoding="utf-8")
    (interdimidri_dir / "index.html").write_text(
        build_interdimidri_index(), encoding="utf-8"
    )
    (interdimidri_dir / "map.html").write_text(
        build_interdimidri_map(), encoding="utf-8"
    )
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
    for item in DEVIL_FULL:
        (devil_dir / f"{item['slug']}.html").write_text(
            build_devil_detail(item), encoding="utf-8"
        )
    for item in PCS:
        (pc_dir / f"{item['slug']}.html").write_text(
            build_pc_detail(item), encoding="utf-8"
        )
    for item in ITEM_FULL:
        (item_dir / f"{item['slug']}.html").write_text(
            build_item_detail(item), encoding="utf-8"
        )
    for item in GATES:
        (gates_dir / f"{item['slug']}.html").write_text(
            build_gates_detail(item), encoding="utf-8"
        )
    for item in ANOMALIES:
        (anomaly_dir / f"{item['slug']}.html").write_text(
            build_anomaly_detail(item), encoding="utf-8"
        )
    for item in GUS:
        (gu_dir / f"{item['slug']}.html").write_text(
            build_gu_detail(item), encoding="utf-8"
        )
    for item in GHOULS:
        (ghoul_dir / f"{item['slug']}.html").write_text(
            build_ghoul_detail(item), encoding="utf-8"
        )
    for item in SINS:
        (sins_dir / f"{item['slug']}.html").write_text(
            build_sins_detail(item), encoding="utf-8"
        )
    for item in SHADOWS:
        (shadow_dir / f"{item['slug']}.html").write_text(
            build_shadow_detail(item), encoding="utf-8"
        )
    for item in INTERDIMIDRI:
        (interdimidri_dir / f"{item['slug']}.html").write_text(
            build_interdimidri_detail(item), encoding="utf-8"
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
        f"1 világtérkép {len(world_map_markers)} markerrel, "
        f"1 MTF-index és {MTF_TOTAL} MTF-dosszié, "
        f"1 SCP-DEVIL-index és {DEVIL_FULL_TOTAL} SCP-DEVIL-dosszié, "
        f"1 SCP-DEVIL-3K-index és {DEVIL_SIMPLE_TOTAL} egyszerű ördög, "
        f"1 SCP-PC-index és {PC_TOTAL} SCP-PC-dosszié, "
        f"1 SCP-ITEM-index és {ITEM_FULL_TOTAL} SCP-ITEM-dosszié, "
        f"1 SCP-ITEM-10K-index és {ITEM_SIMPLE_TOTAL} egyszerű tárgy, "
        f"1 SCP-GATES-index és {GATES_TOTAL} SCP-GATES-dosszié, "
        f"1 SCP-ANOMALY-index és {ANOMALY_TOTAL} SCP-ANOMALY-dosszié, "
        f"1 SCP-GU-index és {GU_TOTAL} SCP-GU-dosszié, "
        f"1 SCP-GHOUL-index és {GHOUL_TOTAL} SCP-GHOUL-dosszié, "
        f"1 SCP-SINS-index és {SINS_TOTAL} SCP-SINS-dosszié, "
        f"1 SCP-SHADOW-index és {SHADOW_TOTAL} SCP-SHADOW-dosszié, "
        f"1 Illuminatus Könyvtár-index és {LIBRARY_TOTAL} könyv, "
        f"1 Keter feletti szintoldal és {LEVELS_TOTAL} szint, "
        f"1 SCP-7K-katalógus és {SIMPLE_TOTAL} egyszerű SCP, "
        f"1 Interdimidri-index és {INTERDIMIDRI_TOTAL} Interdimidri-dosszié, "
        f"1 tanácsindex és {COUNCIL_TOTAL} tanácsdosszié, "
        f"1 interdimenziós index és {DIMENSION_TOTAL} interdimenziós dosszié."
    )
    print(f"Kimenő egyedi hivatkozások: {TOTAL_LINKS}")
    print(f"Könyvtár: {ROOT}")


if __name__ == "__main__":
    main()
