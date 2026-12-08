"""A seed-alapú világtérkép generátorának tesztjei."""

from __future__ import annotations

from world_map import (
    MAP_HEIGHT,
    MAP_SEED,
    MAP_WIDTH,
    REGIONS,
    build_svg,
    marker_position,
)


def test_marker_positions_are_deterministic_and_in_bounds():
    first = marker_position("scp", "SCP-001")
    second = marker_position("scp", "SCP-001")
    assert first == second
    assert first != marker_position("scp", "SCP-002")
    assert first != marker_position("devil", "SCP-001")
    for section, code in (
        ("scp", "SCP-001"),
        ("devil", "SCP-DEVIL-001"),
        ("shadow", "SCP-SHADOW-001"),
        ("library", "ILL-0001"),
        ("catalog", "SCP-7K"),
    ):
        x, y = marker_position(section, code)
        assert 0 <= x <= MAP_WIDTH
        assert 0 <= y <= MAP_HEIGHT


def test_map_svg_contains_seeded_regions():
    svg = build_svg({"scp": 3000, "shadow": 1000, "catalog": 3})
    assert MAP_SEED in svg
    assert svg.startswith("<svg")
    assert len(REGIONS) == 17
    assert all(region["label"] for region in REGIONS.values())
