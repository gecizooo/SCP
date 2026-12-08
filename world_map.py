# -*- coding: utf-8 -*-
"""Seed-alapú képzeletbeli világtérkép az SCP Entitásarchívumhoz."""

from __future__ import annotations

import math
import random
from typing import Iterable

MAP_SEED = "scp-entitas-archivum-2026-12-08"
MAP_WIDTH = 2400
MAP_HEIGHT = 1600

REGIONS = {
    "scp": {
        "label": "SCP-FŐARCHÍVUM",
        "cx": 1200, "cy": 800, "rx": 520, "ry": 330,
        "color": "#e2473c",
    },
    "devil": {
        "label": "DÉMON ÖRÖKSÉG",
        "cx": 420, "cy": 430, "rx": 295, "ry": 240,
        "color": "#d77a7a",
    },
    "shadow": {
        "label": "ÁRNYÉKBIBIRODALOM",
        "cx": 1930, "cy": 450, "rx": 310, "ry": 255,
        "color": "#7e9bd7",
    },
    "sins": {
        "label": "FŐBŰNÖK BIRTOKA",
        "cx": 440, "cy": 1190, "rx": 280, "ry": 235,
        "color": "#d7b46a",
    },
    "item": {
        "label": "TÁRGYAK VÖLGYE",
        "cx": 1200, "cy": 1320, "rx": 310, "ry": 215,
        "color": "#6fbf8b",
    },
    "gates": {
        "label": "KAPUK TENGERE",
        "cx": 1200, "cy": 255, "rx": 305, "ry": 180,
        "color": "#b48bd7",
    },
    "anomaly": {
        "label": "ANOMÁLIA-ZÓNA",
        "cx": 1940, "cy": 1150, "rx": 300, "ry": 230,
        "color": "#d77ad7",
    },
    "gu": {
        "label": "GU-SZIGETEK",
        "cx": 2130, "cy": 1390, "rx": 220, "ry": 150,
        "color": "#7ad7c8",
    },
    "ghoul": {
        "label": "GHOUL-NEGYED",
        "cx": 760, "cy": 1435, "rx": 250, "ry": 155,
        "color": "#c8876a",
    },
    "pc": {
        "label": "PC-HÁLÓZAT",
        "cx": 165, "cy": 800, "rx": 215, "ry": 220,
        "color": "#7a9bd7",
    },
    "mtf": {
        "label": "MTF-BÁZISOK",
        "cx": 690, "cy": 185, "rx": 260, "ry": 155,
        "color": "#9fc3e6",
    },
    "interdimidri": {
        "label": "INTERDIMIDRI",
        "cx": 2070, "cy": 235, "rx": 230, "ry": 180,
        "color": "#b0b0d7",
    },
    "dimension": {
        "label": "DIMENZIÓKAPU",
        "cx": 2240, "cy": 790, "rx": 155, "ry": 220,
        "color": "#d7b0e6",
    },
    "council": {
        "label": "TANÁCSOK TORONY",
        "cx": 990, "cy": 1500, "rx": 145, "ry": 95,
        "color": "#e6d7a0",
    },
    "levels": {
        "label": "KETER+ SZINTEK",
        "cx": 1510, "cy": 1505, "rx": 165, "ry": 95,
        "color": "#d7c37a",
    },
    "library": {
        "label": "ILLUMINATUS KÖNYVTÁR",
        "cx": 1635, "cy": 1340, "rx": 190, "ry": 115,
        "color": "#a0c3a0",
    },
    "catalog": {
        "label": "KATALÓGUSOK",
        "cx": 285, "cy": 1490, "rx": 175, "ry": 105,
        "color": "#9fd9b3",
    },
}

ROAD_PAIRS = (
    ("pc", "devil"), ("devil", "mtf"), ("devil", "scp"),
    ("mtf", "gates"), ("gates", "scp"), ("gates", "interdimidri"),
    ("scp", "shadow"), ("shadow", "interdimidri"), ("shadow", "anomaly"),
    ("scp", "item"), ("scp", "anomaly"), ("item", "library"),
    ("item", "levels"), ("item", "sins"), ("sins", "ghoul"),
    ("ghoul", "catalog"), ("catalog", "pc"), ("anomaly", "gu"),
    ("dimension", "shadow"), ("dimension", "anomaly"), ("council", "item"),
)


def _ellipse_points(cx: float, cy: float, rx: float, ry: float, rng: random.Random, count: int = 16) -> list[tuple[float, float]]:
    points = []
    for index in range(count):
        angle = (2 * math.pi * index) / count
        jitter = rng.uniform(0.82, 1.14)
        points.append(
            (
                round(cx + math.cos(angle) * rx * jitter, 1),
                round(cy + math.sin(angle) * ry * jitter, 1),
            )
        )
    return points


def _path(points: Iterable[tuple[float, float]]) -> str:
    points = list(points)
    if not points:
        return ""
    return "M " + " L ".join(f"{x} {y}" for x, y in points) + " Z"


def marker_position(section: str, code: str, seed: str = MAP_SEED) -> tuple[float, float]:
    """Deterministikus markerpozíció a szekció és az azonosító alapján."""
    region = REGIONS.get(section, REGIONS["scp"])
    rng = random.Random(f"{seed}:marker:{section}:{code}")
    angle = rng.random() * math.tau
    radius = math.sqrt(rng.random()) * 0.90
    x = region["cx"] + math.cos(angle) * region["rx"] * radius
    y = region["cy"] + math.sin(angle) * region["ry"] * radius
    x = max(20.0, min(MAP_WIDTH - 20.0, x))
    y = max(20.0, min(MAP_HEIGHT - 20.0, y))
    return round(x, 1), round(y, 1)


def build_svg(counts: dict[str, int], seed: str = MAP_SEED) -> str:
    rng = random.Random(f"{seed}:terrain")
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{MAP_WIDTH}" height="{MAP_HEIGHT}" viewBox="0 0 {MAP_WIDTH} {MAP_HEIGHT}">',
        '<defs>',
        '<radialGradient id="ocean" cx="50%" cy="46%" r="74%">',
        '<stop offset="0%" stop-color="#121923"/>',
        '<stop offset="62%" stop-color="#0b1017"/>',
        '<stop offset="100%" stop-color="#070a0e"/>',
        '</radialGradient>',
        '<filter id="softGlow"><feGaussianBlur stdDeviation="9"/></filter>',
        '</defs>',
        f'<rect width="{MAP_WIDTH}" height="{MAP_HEIGHT}" fill="url(#ocean)"/>',
    ]

    # Finom tengeri rácsvonalak
    for x in range(0, MAP_WIDTH + 1, 100):
        parts.append(
            f'<line x1="{x}" y1="0" x2="{x}" y2="{MAP_HEIGHT}" stroke="#dbe7f5" stroke-opacity="0.026" stroke-width="1"/>'
        )
    for y in range(0, MAP_HEIGHT + 1, 100):
        parts.append(
            f'<line x1="0" y1="{y}" x2="{MAP_WIDTH}" y2="{y}" stroke="#dbe7f5" stroke-opacity="0.026" stroke-width="1"/>'
        )

    # Szigetek / régiók
    for key, region in REGIONS.items():
        color = region["color"]
        path = _path(_ellipse_points(region["cx"], region["cy"], region["rx"], region["ry"], rng))
        inner = _path(
            _ellipse_points(
                region["cx"],
                region["cy"],
                region["rx"] * 0.74,
                region["ry"] * 0.74,
                rng,
                count=18,
            )
        )
        parts.append(
            f'<path d="{path}" fill="{color}" fill-opacity="0.10" stroke="{color}" stroke-opacity="0.56" stroke-width="2"/>'
        )
        parts.append(
            f'<path d="{inner}" fill="none" stroke="{color}" stroke-opacity="0.17" stroke-width="1.2" stroke-dasharray="5 10"/>'
        )
    # A régiócímkék külön Leaflet-pane-en jelennek meg, hogy a klaszterek ne takarják el őket.

    # Összekötő „útvonalak”
    for left, right in ROAD_PAIRS:
        a = REGIONS[left]
        b = REGIONS[right]
        mx = (a["cx"] + b["cx"]) / 2 + rng.uniform(-70, 70)
        my = (a["cy"] + b["cy"]) / 2 + rng.uniform(-70, 70)
        parts.append(
            f'<path d="M {a["cx"]} {a["cy"]} Q {mx:.0f} {my:.0f} {b["cx"]} {b["cy"]}" fill="none" stroke="#f2e9d6" stroke-opacity="0.085" stroke-width="1.6" stroke-dasharray="7 12"/>'
        )

    # Csillagpor / apró szigetek
    for _ in range(230):
        x = rng.randint(30, MAP_WIDTH - 30)
        y = rng.randint(30, MAP_HEIGHT - 30)
        radius = rng.uniform(0.7, 2.2)
        opacity = rng.uniform(0.06, 0.20)
        parts.append(
            f'<circle cx="{x}" cy="{y}" r="{radius:.1f}" fill="#dbe7f5" fill-opacity="{opacity:.2f}"/>'
        )

    # Keret és sarokjelölések
    parts.append(
        f'<rect x="26" y="26" width="{MAP_WIDTH - 52}" height="{MAP_HEIGHT - 52}" fill="none" stroke="#dbe7f5" stroke-opacity="0.10" stroke-width="1"/>'
    )
    for x, y in ((26, 26), (MAP_WIDTH - 26, 26), (26, MAP_HEIGHT - 26), (MAP_WIDTH - 26, MAP_HEIGHT - 26)):
        parts.append(
            f'<circle cx="{x}" cy="{y}" r="3" fill="#e2473c" fill-opacity="0.75"/>'
        )

    # Cím
    parts.append(
        '<text x="58" y="76" fill="#f2e9d6" fill-opacity="0.75" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="17" letter-spacing="4">ENTITÁS-ARCHÍVUM / VILÁGTÉRKÉP</text>'
    )
    parts.append(
        f'<text x="58" y="101" fill="#dbe7f5" fill-opacity="0.38" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10" letter-spacing="1.8">SEED: {seed}</text>'
    )

    # Iránytű
    compass_x, compass_y = MAP_WIDTH - 145, MAP_HEIGHT - 155
    parts.append(
        f'<circle cx="{compass_x}" cy="{compass_y}" r="52" fill="#070a0e" fill-opacity="0.55" stroke="#dbe7f5" stroke-opacity="0.16"/>'
    )
    parts.append(
        f'<path d="M {compass_x} {compass_y - 40} L {compass_x - 12} {compass_y + 27} L {compass_x} {compass_y + 13} L {compass_x + 12} {compass_y + 27} Z" fill="#e2473c" fill-opacity="0.72"/>'
    )
    parts.append(
        f'<text x="{compass_x}" y="{compass_y - 62}" text-anchor="middle" fill="#dbe7f5" fill-opacity="0.65" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="13" letter-spacing="2">N</text>'
    )

    # Skála
    parts.append(
        f'<line x1="{MAP_WIDTH - 330}" y1="{MAP_HEIGHT - 48}" x2="{MAP_WIDTH - 170}" y2="{MAP_HEIGHT - 48}" stroke="#dbe7f5" stroke-opacity="0.38" stroke-width="2"/>'
    )
    parts.append(
        f'<text x="{MAP_WIDTH - 250}" y="{MAP_HEIGHT - 56}" text-anchor="middle" fill="#dbe7f5" fill-opacity="0.42" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="9" letter-spacing="1.4">ISMERETLEN EGYSÉG</text>'
    )

    parts.append("</svg>")
    return "\n".join(parts)
