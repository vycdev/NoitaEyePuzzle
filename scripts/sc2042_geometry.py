"""Expand repaired coordinates and attach Noita glyphs only when supplied."""

from collections import Counter, defaultdict
from itertools import combinations

from sc2042_runtime import LAYOUT_CHECK, LAYOUT_FILE, N, ROOT, pin, read


def geometry(layout):
    forks = {(i, j): depth for i, j, depth in layout["opening_pairs"]}
    lengths = layout["lengths"]
    assert set(forks) == set(combinations(range(len(lengths)), 2))
    support = defaultdict(list)
    for w, (i, s, j, t, width) in enumerate(layout["windows"]):
        assert forks[i, j] < min(s, t) and (t - s) % N
        assert 0 <= s < s + width <= lengths[i] and 0 <= t < t + width <= lengths[j]
        for k in range(width):
            support[i, s + k, j, t + k].append(w)
    return sorted(support.items())


def intake():
    layout = read(LAYOUT_FILE)["layout"]
    prior = read(LAYOUT_CHECK)
    coordinates = geometry(layout)
    offsets = Counter(str(t - s) for (i, s, j, t), _ in coordinates)
    assert layout["n"] == N and sum(layout["lengths"]) == 1027
    assert len(coordinates) == prior["unique_pairs"] == prior["post_fork_pairs"] == 246
    assert offsets == prior["offset_counts"] and len(layout["windows"]) == 18
    assert sum(len(w) for _, w in coordinates) == prior["window_occurrences"] == 281
    ledger = ("notes/IDEAS.md", "notes/EYE_FACTS.md", "data/research-map.json")
    return dict(status="PASS", eye_glyph_reads=0, windows=18, unique_pairs=len(coordinates),
                offset_counts=dict(offsets), window_occurrences=281, geometry=coordinates,
                checked=[pin(path) for path in (LAYOUT_FILE, LAYOUT_CHECK, *(ROOT / p for p in ledger))],
                duplicate_review={
                    "1854": "L1249 and other practice arms, truncated graph, cycle count primary. No Eye read.",
                    "2007": "Starting-deck ranking with supplied space move and timing. No Eye test.",
                    "1943": "Pending chain test on specific insertion hypotheses and common anchors.",
                    "2011": "Exact literal-copy schedule feasibility under a space move.",
                    "2034": "Tie components and cuts with repaired geometry, without signed offsets.",
                    "PMG-powers": "Exact composition conflict for selected offsets, without this matched test."
                })


def arrows(bodies, coordinates):
    result = []
    for (i, s, j, t), windows in coordinates:
        a, b = bodies[i][s], bodies[j][t]
        assert type(a) is int and type(b) is int and 0 <= a < N and 0 <= b < N
        result.append((a, b, t - s, windows))
    return result


def direct_recount(bodies, windows, order):
    pairs = {
        (i, x, j, y)
        for i, s, j, t, width in windows
        for x, y in zip(range(s, s + width), range(t, t + width), strict=True)
    }
    return sum(order[(order.index(bodies[i][x]) + y - x) % len(order)] == bodies[j][y]
               for i, x, j, y in pairs)
