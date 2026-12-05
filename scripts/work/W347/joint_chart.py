"""Certify compatibility of two relaxed crib pairs under a single chart."""

import json
import random
import sys
from collections import Counter
from itertools import combinations
from time import perf_counter

from erasure import conflicts, indices
from prefix_audit import same_opening, shared_cells
from screen import LABELS, OUT, SHORT_NAMES, Arm, Slice, drawn_chart, read_eyes, source_arms


def chart_graph(arm, readings):
    sequence = arm.first + arm.second
    glyphs = readings[0][0] + readings[0][1] + readings[1][0] + readings[1][1]
    adjacency = conflicts(sequence + sequence, glyphs)
    width = len(sequence)
    edges = tuple((1 << i) | (1 << j) for i in range(len(adjacency)) for j in indices(adjacency[i]) if j > i)
    blocks = ((1 << width) - 1, ((1 << width) - 1) << width)
    return edges, blocks


def support_masks(arm, permitted):
    n, size = len(arm.first), len(arm.first) + len(arm.second)
    return [[((1 << i | 1 << (n + j)) << (case * size), terminal) for i, j, terminal in links]
            for case, links in enumerate(permitted)]


def enough(masks, erased, threshold):
    retained = [terminal for bits, terminal in masks if not bits & erased]
    return len(retained) >= threshold and any(retained)


def dual_search(edges, blocks, masks, threshold, budgets):
    def branch(remaining, erased, limits):
        if not all(enough(links, erased, threshold) for links in masks):
            return False
        if not remaining:
            return True
        available = (blocks[0] if limits[0] else 0) | (blocks[1] if limits[1] else 0)
        pivots = [edge & available for edge in remaining]
        if 0 in pivots:
            return False
        pivot = min(pivots, key=lambda x: x & (x - 1) != 0)
        for position in indices(pivot):
            bit = 1 << position
            side = int(bool(bit & blocks[1]))
            after = list(limits)
            after[side] -= 1
            if branch(tuple(edge for edge in remaining if not edge & bit), erased | bit, after):
                return True
        return False

    return branch(edges, 0, budgets)


def independent_masks(edges, blocks, masks, threshold, budgets):
    own = [[edge for edge in edges if edge & mask == edge] for mask in blocks]
    both = [edge for edge in edges if all(edge & mask for mask in blocks)]
    incident = 0
    for edge in edges:
        incident |= edge
    choices = [[], []]
    for side in range(2):
        for size in range(budgets[side] + 1):
            for erase in combinations(indices(blocks[side] & incident), size):
                mask = sum(1 << position for position in erase)
                if all(mask & edge for edge in own[side]) and enough(masks[side], mask, threshold):
                    choices[side].append(mask)
    possible = {0} if choices[1] else set()
    for mask in choices[1]:
        subset = mask
        while subset:
            possible.add(subset)
            subset = (subset - 1) & mask
    for left in choices[0]:
        obligatory = 0
        for edge in both:
            if not edge & left:
                obligatory |= edge & blocks[1]
        if obligatory in possible:
            return True
    return False


def certified(arm, readings, permitted, threshold, budgets):
    glyphs_a = readings[0][0] + readings[0][1]
    glyphs_b = readings[1][0] + readings[1][1]
    differences = sum(a != b for a, b in zip(glyphs_a, glyphs_b))
    edges, blocks = chart_graph(arm, readings)
    masks = support_masks(arm, permitted)
    exact = dual_search(edges, blocks, masks, threshold, budgets)
    assert exact == independent_masks(edges, blocks, masks, threshold, budgets)
    assert not exact or differences <= sum(budgets)
    return exact


def controls():
    rng = random.Random("W347:joint:v1")
    tiny = Counter()
    for i in range(96):
        a, b = [tuple(rng.sample("ABCDEF", rng.randrange(2, 6))) for _ in range(2)]
        arm = Arm("tiny", a, b, 2)
        chart = drawn_chart(a + b, rng)
        readings = []
        for j in range(2):
            if j and i % 2:
                chart = drawn_chart(a + b, rng)
            left = tuple(chart[token] for token in a)
            other = [chart[token] for token in b]
            if i % 3:
                other[rng.randrange(len(b))] = rng.randrange(7)
            readings.append((left, tuple(other)))
        terminal = set(range(len(b) - 2, len(b)))
        permitted = [shared_cells(arm, *reading, terminal) for reading in readings]
        result = certified(arm, readings, permitted, 1 + i % 2, (i % 3, (i + 1) % 3))
        tiny[str(result)] += 1
    arm = source_arms()[1]
    a, b = arm.first, arm.second
    terminal = set(range(12, 16))
    rows = []
    for i in range(16):
        for common in (True, False):
            chart = drawn_chart(a + b, rng)
            readings = []
            for j in range(2):
                if j and not common:
                    chart = drawn_chart(a + b, rng)
                left = tuple(chart[token] for token in a)
                right = [chart[token] for token in b]
                if common:
                    selected = rng.sample([k for k, token in enumerate(b) if token not in a], (i + j) % 5)
                    available = [glyph for glyph in LABELS if glyph not in chart.values()]
                    for k, glyph in zip(selected, rng.sample(available, len(selected))):
                        right[k] = glyph
                readings.append((left, tuple(right)))
            permitted = [shared_cells(arm, *reading, terminal) for reading in readings]
            outcome = certified(arm, readings, permitted, arm.threshold, (4, 4))
            assert outcome == common
            rows.append([common, outcome])
    return {"tiny": tiny, "full": rows}


def decode_coordinates(coords):
    return tuple(Slice(SHORT_NAMES.index(panel), start, stop) for panel, start, stop in coords)


def main(start_utc):
    clock = perf_counter()
    checks = controls()
    arm = source_arms()[1]
    eyes, replay = read_eyes()
    prefixes = same_opening(eyes, replay)
    prior = json.loads(OUT.joinpath("prefix_audit.json").read_text(encoding="utf-8"))["observed"]["records"]
    terminal = set(range(12, 16))
    results = {}
    for prefix_free in (False, True):
        rows = [decode_coordinates(row["coordinates"]) for row in prior
                if not prefix_free or row["prefix_free_minimum"] is not None]
        footprints = [a.cells() | b.cells() for a, b in rows]
        differences_by_case, by_panel = Counter(), Counter()
        survivors = []
        attempted = 0
        for i, j in combinations(range(len(rows)), 2):
            if footprints[i] & footprints[j]:
                continue
            pair_a, pair_b = rows[i], rows[j]
            views = [tuple(slab.take(eyes) for slab in entry) for entry in (pair_a, pair_b)]
            verify = [tuple(slab.take(replay) for slab in entry) for entry in (pair_a, pair_b)]
            assert views == verify
            diffs = sum(x != y for x, y in zip(views[0][0] + views[0][1], views[1][0] + views[1][1]))
            lower_bound_witness = [((a.panel, a.start + k), (b.panel, b.start + k))
                                   for a, b in zip(pair_a, pair_b) for k in range(a.stop - a.start)
                                   if replay[a.panel][a.start + k] != replay[b.panel][b.start + k]]
            witnesses = [cell for pair in lower_bound_witness for cell in pair]
            assert diffs == len(lower_bound_witness) and len(witnesses) == len(set(witnesses))
            differences_by_case[diffs] += 1
            if {s.panel for s in pair_a}.isdisjoint(s.panel for s in pair_b):
                by_panel[diffs] += 1
            if diffs > 8:
                continue
            attempted += 1
            permitted = []
            for (a, b), view in zip((pair_a, pair_b), verify):
                links = shared_cells(arm, *view, terminal)
                kept = [link for link in links if not (
                    prefix_free and a.panel != b.panel and a.start + link[0] == b.start + link[1] < prefixes[a.panel, b.panel])]
                permitted.append(kept)
            if certified(arm, views, permitted, arm.threshold, (4, 4)):
                survivors.append([[slab.coordinates() for slab in pair] for pair in (pair_a, pair_b)])
        results["prefix_free" if prefix_free else "all"] = {
            "locations": len(rows), "disjoint_pairs": sum(differences_by_case.values()),
            "corresponding_slot_disagreements": differences_by_case,
            "different_panels_slot_disagreements": by_panel,
            "joint_searches_required": attempted, "joint_matches": survivors,
        }
    result = {"started_utc": start_utc, "wall_seconds": perf_counter() - clock,
              "control": checks, "eye": results}
    OUT.joinpath("joint_chart.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results))


if __name__ == "__main__":
    main(sys.argv[1])
