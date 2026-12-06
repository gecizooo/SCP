# -*- coding: utf-8 -*-
"""Interdimidri random térképgenerátor + SCP-INTERDIMIDRI-101–200 blokk.

A script:
- generál egy 10×10-es, 100 csomópontos glyph-térképet random anomáliákkal,
- elmenti data/interdimidri_map.json-be,
- hozzáfűz 100 új meta-dossziét a data/interdimidri.json fájlhoz,
- a build.py ebből rajzolja meg a külön interdimidri/map.html oldalt.
"""

from __future__ import annotations

import json
import random
import shutil
from datetime import datetime
from pathlib import Path

ROOT = Path("/home/mart/scp-entitas-archivum")
DATA_FILE = ROOT / "data" / "interdimidri.json"
MAP_FILE = ROOT / "data" / "interdimidri_map.json"
BACKUP_DIR = Path("/tmp/opencode/archive_backups")

SEED = 20261206
GLYPH_ALPHABET = "-_>;*<:!?~^=+|/\\"
WIDTH = 10
HEIGHT = 10

ANOMALY_TYPES = [
    ("Fény-anomália", "a fény 11 perccel később érkezik a mezőre"),
    ("Hangtalan rés", "a mező körül a hang 11 másodperccel később hallatszik"),
    ("Időcsomó", "a mező órája minden 11. percben visszalép egyet"),
    ("Tükrözött mező", "a szomszédos mezők glyph-jei felcserélődnek"),
    ("Cache-szellem", "egy törölt glyph-sor 11 másodperc után visszatér"),
    ("Glyph-csomópont", "a csomópont 11 új jelet oszt szét a szomszédoknak"),
    ("Határnév", "a mező neve 11 sorral a térkép elé kerül"),
    ("Port-reset", "a mező 11. érintésre csendesen újraindul"),
    ("Emlék-folt", "a mező egy 11 évvel korábbi glyph-mintát őriz"),
    ("Óra-eltolás", "a mező időbélyege 11 perccel a jelen előtt van"),
]

CLASS_CYCLE = [
    "Safe", "Euclid", "Euclid", "Safe", "Euclid",
    "Keter", "Euclid", "Safe", "Euclid", "Euclid",
    "Keter", "Safe", "Euclid", "Euclid", "Safe",
    "Euclid", "Keter", "Safe", "Euclid", "Keter",
]
STATUSES = ["Fölérendelt", "Rögzített", "Megfigyelt", "Jelölt", "Csendes"]


def glyph_word(rng: random.Random) -> str:
    return "".join(rng.choice(GLYPH_ALPHABET) for _ in range(rng.randint(2, 6)))


def glyph_utterance(rng: random.Random, forbidden: set[str]) -> str:
    for _ in range(100):
        value = " ".join(glyph_word(rng) for _ in range(rng.randint(3, 8)))
        if value not in forbidden:
            forbidden.add(value)
            return value
    raise RuntimeError("Nem sikerült egyedi glyph-sort generálni.")


def glyph_name(rng: random.Random) -> str:
    return " ".join(glyph_word(rng) for _ in range(2))


def class_note(danger_class: str) -> str:
    if danger_class == "Keter":
        return (
            "A Keter besorolás azért van, mert a térkép csomópontja néha a "
            "Dimenzió-index fölött is megjelenik; kárt eddig nem okozott."
        )
    if danger_class == "Euclid":
        return (
            "A Euclid besorolás azért van, mert az anomália időnként váratlanul, "
            "de mindig rögzíthető módon bukkan fel."
        )
    return "A Safe besorolás azt jelenti, hogy a csomópont gond nélkül olvasható."


def build_dossier(
    *,
    number: int,
    x: int,
    y: int,
    anomaly: str,
    anomaly_hu: str,
    utterance: str,
    translation: str,
    alias: str,
    danger_class: str,
    status: str,
    r1: str,
    r2: str,
) -> dict:
    code = f"SCP-INTERDIMIDRI-{number:03d}"
    detail_num = 11 + (number - 101) % 11
    effect = (
        f"A térkép {x + 1}. sorának {y + 1}. oszlopában {anomaly_hu}."
    )
    usage = (
        "A glyph-jelet 11 másodpercig kell a térkép fölött rögzíteni; a "
        "csomópontot nem kell kiejteni, csak a naplóba másolni."
    )
    origin = (
        "a random térképgenerátor 2026-12-06-os, 20261206 maggal indított "
        "futásából származik"
    )

    description = [
        (
            f"Az {code} az Interdimidri random térkép {number - 100}. "
            f"csomópontjához kötött meta-dosszié. A mezőn {anomaly} jelenik meg; "
            f"{anomaly_hu}. A fölérendelt réteg minden megfigyelés során "
            "csendesen, károkozás nélkül viselkedett."
        ),
        (
            f"A dosszié beszéde: {utterance} Fordítása: {translation} "
            f"A térkép naplója {detail_num} alkalommal rögzítette ugyanazt a "
            "glyph-mintázatot ezen a koordinátán."
        ),
        (
            "Az O9 Tanács és a fölérendelt archívum jelentése szerint "
            f"{origin}. {class_note(danger_class)} A csomópontot ezért a "
            "külön interdimidri/map.html oldalon, a szomszédos glyph-élekkel "
            "együtt őrzik."
        ),
    ]

    benefits = [
        anomaly_hu,
        "a glyph-sor mindenkinél egyformán, kiejtés nélkül rögzíthető",
        f"a {x + 1}. sor {y + 1}. oszlopa után a térkép rendezettebb lesz",
        f"{detail_num}. megfigyeléskor is ugyanazt a jelet mutatta",
    ]

    instructions = [
        "Nyisd meg a külön interdimidri/map.html térképet.",
        f"Keresd meg a {x + 1}. sor {y + 1}. oszlopában lévő csomópontot.",
        f"Másold a glyph-sort a felső naplóba: {utterance}",
    ]

    notes = [
        (
            "Térkép-koordináta / Map coordinate — HU: "
            f"sor {x + 1}, oszlop {y + 1} | EN: row {x + 1}, column {y + 1}."
        ),
        (
            "Glyph-nyelv / Glyph language — HU: A jeleket nem kell kiejteni, "
            "csak rögzíteni; a fordítás mindig magyarul olvasható. | EN: The "
            "glyphs are not pronounced, only recorded."
        ),
        f"Kapcsolódó dossziék / Related dossiers: {r1}, {r2}",
    ]

    return {
        "code": code,
        "name": f"A {number:03d}-as {anomaly}",
        "alias": alias,
        "category": "Térkép-anomália",
        "effect": effect,
        "usage": usage,
        "origin": origin + ".",
        "quote": utterance,
        "utterance": utterance,
        "translation": translation,
        "danger_class": danger_class,
        "status": status,
        "description": description,
        "benefits": benefits,
        "instructions": instructions,
        "notes": notes,
        "related": [r1, r2],
        "order": number,
        "slug": code.lower(),
    }


def main() -> None:
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    existing = data["interdimidri"]
    assert len(existing) == 100, len(existing)
    assert [item["code"] for item in existing] == [
        f"SCP-INTERDIMIDRI-{n:03d}" for n in range(1, 101)
    ]

    rng = random.Random(SEED)
    forbidden_utterances = {item["utterance"] for item in existing}
    all_codes = [f"SCP-INTERDIMIDRI-{n:03d}" for n in range(1, 201)]
    new_codes = all_codes[100:]

    nodes = []
    new_entries = []
    for index in range(100):
        number = 101 + index
        x = index // WIDTH
        y = index % WIDTH
        anomaly, anomaly_hu = ANOMALY_TYPES[rng.randrange(len(ANOMALY_TYPES))]
        utterance = glyph_utterance(rng, forbidden_utterances)
        alias = glyph_name(rng)
        translation = (
            f"A {number:03d}-as {anomaly} csendesen, károkozás nélkül "
            "rögzíthető a fölérendelt térképen."
        )
        danger_class = CLASS_CYCLE[index % 20]
        status = STATUSES[index % 5]
        r1 = all_codes[(number * 7 + 3) % 200]
        r2 = all_codes[(number * 7 + 53) % 200]
        if r1 == all_codes[number - 1]:
            r1 = all_codes[(number * 7 + 4) % 200]
        if r2 == all_codes[number - 1] or r2 == r1:
            r2 = all_codes[(number * 7 + 54) % 200]

        node = {
            "id": f"SCP-INTERDIMIDRI-{number:03d}",
            "x": x,
            "y": y,
            "glyph": utterance,
            "anomaly": anomaly,
            "anomaly_hu": anomaly_hu,
            "utterance": utterance,
            "translation": translation,
            "danger_class": danger_class,
        }
        nodes.append(node)
        new_entries.append(
            build_dossier(
                number=number,
                x=x,
                y=y,
                anomaly=anomaly,
                anomaly_hu=anomaly_hu,
                utterance=utterance,
                translation=translation,
                alias=alias,
                danger_class=danger_class,
                status=status,
                r1=r1,
                r2=r2,
            )
        )

    edges = []
    for index, node in enumerate(nodes):
        x, y = node["x"], node["y"]
        for dx, dy in ((0, 1), (1, 0)):
            nx, ny = x + dx, y + dy
            if nx < WIDTH and ny < HEIGHT:
                target = nodes[nx * WIDTH + ny]
                edges.append(
                    {
                        "from": node["id"],
                        "to": target["id"],
                        "label": glyph_word(rng),
                    }
                )

    combined = existing + new_entries
    all_codes_set = {item["code"] for item in combined}
    assert len(combined) == 200
    assert [item["code"] for item in combined] == all_codes
    assert [item["order"] for item in combined] == list(range(1, 201))
    assert len({item["name"] for item in combined}) == 200
    assert len({item["slug"] for item in combined}) == 200
    assert len({item["utterance"] for item in combined}) == 200
    assert all(set(item["related"]) <= all_codes_set for item in new_entries)
    assert all(item["code"] not in item["related"] for item in new_entries)
    counts = {
        name: sum(item["danger_class"] == name for item in combined)
        for name in ("Safe", "Euclid", "Keter")
    }
    assert counts == {"Safe": 60, "Euclid": 100, "Keter": 40}, counts

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    shutil.copy2(DATA_FILE, BACKUP_DIR / f"interdimidri-{stamp}.json")

    data["interdimidri"] = combined
    data["meta"]["subtitle"] = (
        "200 fölérendelt meta-dosszié, glyph-nyelvvel és egy külön random "
        "anomália-térképpel."
    )
    data["meta"]["disclaimer"] = (
        "Az SCP-INTERDIMIDRI szekció az SCP Entitásarchívum önálló, rajongói "
        "kiegészítése. A benne szereplő SCP-INTERDIMIDRI-001–200 tételek az "
        "Interdimensionális szekció fölé rendelt meta-dossziék; nem részei a fő "
        "3000-es archívumnak, az SCP-DEVIL-nek, az SCP-PC-nek, az "
        "SCP-ITEM-nek, az SCP-GATES-nek vagy az SCP-ANOMALY-nek. A 101–200 "
        "blokkot és a glyph-sorokat a scripts/generate_interdimidri_map.py "
        "random térképgenerátor hozta létre."
    )
    DATA_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    MAP_FILE.write_text(
        json.dumps(
            {
                "meta": {
                    "seed": SEED,
                    "width": WIDTH,
                    "height": HEIGHT,
                    "updated": "2026-12-06",
                    "title": "Interdimidri random anomália-térkép",
                },
                "nodes": nodes,
                "edges": edges,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print("Generálva:", MAP_FILE.name, "és", DATA_FILE.name)
    print("Interdimidri dossziék: 100 + 100 =", len(combined))
    print("Csomópontok:", len(nodes), "Élek:", len(edges))
    print("Osztályok:", counts)
    print("Első új:", new_entries[0]["code"], new_entries[0]["name"])
    print("Utolsó új:", new_entries[-1]["code"], new_entries[-1]["name"])


if __name__ == "__main__":
    main()
