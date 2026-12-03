#!/usr/bin/env python3
"""Replay certificates that no one glyph can serve as the fixed off-bank card."""

from itertools import combinations
import json

from offbank import mask_obstruction
from screen import CAPACITY, RESULTS, literal_pairs, read_eyes, utc


def certificate(glyphs):
    intervals = sorted(literal_pairs(glyphs), key=lambda pair: pair[1] - pair[0])
    supports = {interval: set(glyphs[interval[0]:interval[1] + 1]) for interval in intervals}
    for size in (2, 3):
        for choice in combinations(intervals, size):
            if not set.intersection(*(supports[interval] for interval in choice)):
                return choice
    intersection = set(glyphs)
    chosen = []
    for interval, support in supports.items():
        if intersection - support:
            chosen.append(interval)
            intersection &= support
            if not intersection:
                return tuple(chosen)
    return None


def main():
    offbank = json.loads((RESULTS / "offbank.json").read_text(encoding="utf-8"))
    bodies, independent, fingerprints = read_eyes()
    assert fingerprints == offbank["input_sha256"]
    result = {}
    for panel, glyphs in independent.items():
        candidates = sorted(set(glyphs))
        forced = certificate(glyphs)
        feasible = []
        for candidate in [None, *candidates]:
            mask = tuple(i for i, glyph in enumerate(glyphs) if glyph == candidate)
            if not mask_obstruction(glyphs, mask, CAPACITY, "J"):
                feasible.append(candidate)
        assert not feasible and offbank["bodies"][panel]["J"]["minimum"] is None
        assert forced and not set.intersection(*(set(bodies[panel][l:r + 1]) for l, r in forced))
        result[panel] = {
            "candidate_masks_checked": len(candidates) + 1,
            "intervals": [
                {"cells": [l, r], "endpoint_glyph": glyphs[l], "glyph_support": sorted(set(glyphs[l:r + 1]))}
                for l, r in forced
            ],
        }
        print(panel, forced, [glyphs[l] for l, _ in forced])
    (RESULTS / "fixed_j.json").write_text(json.dumps({"utc": utc(), "bodies": result}, indent=2) + "\n",
                                           encoding="utf-8")


if __name__ == "__main__":
    main()
