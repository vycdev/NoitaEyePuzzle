"""Bound the support of an atlas leg and test pooling across registered intervals."""
from collections import Counter, defaultdict
from itertools import combinations, product
from time import perf_counter

import coverage
import replay
import seam_transfer as main


def key(row):
    return row.left, row.right, row.b - row.a


def pools(rows):
    merged = defaultdict(set)
    for row in rows:
        merged[key(row)].update(range(row.a, row.a + row.length))
    return {entry: sorted(positions) for entry, positions in merged.items()}


def profiles(labels):
    return dict(sorted(Counter(Counter(labels).values()).items()))


def capacity(labels, anchors=2):
    return sum(max(0, n - anchors) for n in Counter(labels).values())


def primary_chart(bodies, merged, setting, width):
    row = setting.passage
    a, b = row.a + setting.x, row.b + setting.y
    offset = row.b - row.a
    left, right = bodies[row.left].labels, bodies[row.right].labels
    eligible = [i for i in merged[key(row)]
                if not (a - width <= i < a + width or b - width <= i + offset < b + width)]
    outside = Counter((left[i], right[i + offset]) for i in eligible)
    left_degree = Counter(a for a, _ in outside)
    right_degree = Counter(b for _, b in outside)
    chart = {a: b for (a, b), n in outside.items()
             if n >= 2 and left_degree[a] == right_degree[b] == 1}
    ranges = (left[a - width:a], left[a:a + width], right[b - width:b], right[b:b + width])
    return chart, ranges, eligible


def independent_chart(tapes, passages, site, width):
    x, y = site.absolute
    a, b = site.legs
    d = b.begin - a.begin
    all_indices = set().union(*(set(range(c.begin, c.end)) for c, e in passages.values()
                                if (c.body, e.body, e.begin - c.begin) == (a.body, b.body, d)))
    blocked = set(range(x - width, x + width)) | set(range(y - d - width, y - d + width))
    eligible = sorted(all_indices - blocked)
    entries = [(tapes[a.body][i], tapes[b.body][i + d]) for i in eligible]
    edges = replay.edges_outside(entries, 2)
    _, flanks, _, _ = replay.window_context(tapes, site, width)
    return edges, flanks, eligible


def mapped_counts(chart, flanks):
    return tuple(sum(glyph in allowed for glyph in flank)
                 for allowed, flank in zip((chart, chart, set(chart.values()), set(chart.values())), flanks))


def pooled_case(bodies, rows, merged, tapes, physical, independent, width, tolerance):
    comparison = {}
    local = {}
    sites = [s for s in main.geometry(bodies, rows, width, tolerance) if s.passage.split != "crossed"]
    oracle = {s.key: s for s in replay.sites_at(physical, independent, width, tolerance)
              if s.split != "crossed"}
    assert set(oracle) == {s.key for s in sites}
    for s in sites:
        chart, flanks, eligible = primary_chart(bodies, merged, s, width)
        reference, expected_flanks, expected_eligible = independent_chart(tapes, independent, oracle[s.key], width)
        assert reference == chart and expected_flanks == flanks and eligible == expected_eligible
        comparison[s.key] = mapped_counts(chart, flanks)
        local[s.key] = coverage.primary_support(bodies, s, width, 2)
    eligible_training = sorted({s.passage.name for s in sites
                                if s.passage.split == "train" and all(comparison[s.key])})
    eligible_held = [sorted({s.passage.name for s in block if s.passage.split == "held"
                             and all(comparison[s.key])}) for block, _ in main.components(sites)]
    viable = bool(eligible_training and any(a != b for x, y in combinations(eligible_held, 2)
                                            for a, b in product(x, y)))
    return {
        "width": width, "tolerance": tolerance,
        "training": eligible_training, "held_components": [g for g in eligible_held if g],
        "viable": viable,
        "changed": [{"setting": s.key, "local": local[s.key], "pooled": comparison[s.key]}
                    for s in sites if local[s.key] != comparison[s.key]],
        "scorable": [{"setting": s.key, "mapped": comparison[s.key]}
                     for s in sites if all(comparison[s.key])],
    }


def partitions(n, least=1):
    if n == 0:
        yield ()
        return
    for first in range(least, n + 1):
        for rest in partitions(n - first, first):
            yield (first, *rest)


def verify_bound():
    checks = Counter()
    for n in range(11):
        for counts in partitions(n):
            labels = tuple(i for i, size in enumerate(counts) for _ in range(size))
            expected = [0, 0, 0]
            for mask in range(1 << n):
                scored = Counter(label for i, label in enumerate(labels) if mask & (1 << i))
                complement = Counter(label for i, label in enumerate(labels) if not mask & (1 << i))
                for j, k in enumerate((1, 2, 3)):
                    actual = sum(count for label, count in scored.items() if complement[label] >= k)
                    expected[j] = max(expected[j], actual)
                    checks["mask_threshold_checks"] += 1
            assert expected == [capacity(labels, anchors=k) for k in (1, 2, 3)]
            checks["multiplicity_shapes"] += 1
    return checks


def minimum_anchors(tapes, site):
    outside, flanks, left, right = replay.window_context(tapes, site, 6)
    lookup = dict(zip(left, right))
    inverse = dict(zip(right, left))
    aligned = Counter(outside)
    arrows = defaultdict(int)
    for block, flank in enumerate(flanks):
        for glyph in flank:
            edge = (glyph, lookup[glyph]) if block < 2 else (inverse[glyph], glyph)
            arrows[edge] |= 1 << block
    options = [(edge, mask, max(0, 2 - aligned[edge])) for edge, mask in sorted(arrows.items())]
    states = {0: 0}
    for _, mask, cost in options:
        extended = states.copy()
        for covered, price in states.items():
            n = covered | mask
            extended[n] = min(price + cost, extended.get(n, float("inf")))
        states = extended

    exhaustive = []
    for bits in range(1 << len(options)):
        subset = [item for i, item in enumerate(options) if bits & (1 << i)]
        union = 0
        for _, mask, _ in subset:
            union |= mask
        if union == 15:
            exhaustive.append((sum(cost for _, _, cost in subset), len(subset), subset))
    cheapest = min(exhaustive)
    assert cheapest[0] == states[15]
    return {"setting": site.key, "candidates": options, "subsets_checked": 1 << len(options),
            "min_added_cells": cheapest[0], "one_witness": cheapest[2]}


def run():
    start = perf_counter()
    bodies = main.load_eye()
    rows = main.read_atlas()
    tapes, physical, independent = replay.independent_inputs()
    merged = pools(rows)
    cases = [pooled_case(bodies, rows, merged, tapes, physical, independent, width, tolerance)
             for width in range(1, 13) for tolerance in range(4)]
    row_bounds = {p.name: {"capacity": capacity(main.legs(bodies, p)[0]),
                           "multiplicity": profiles(main.legs(bodies, p)[0])} for p in rows}
    pooled_bounds = []
    for scope, positions in sorted(merged.items()):
        left, right, d = scope
        left_values = tuple(tapes[left][i] for i in positions)
        right_values = tuple(tapes[right][i + d] for i in positions)
        pooled_bounds.append({"scope": scope, "cells": len(positions),
                              "rows": [p.name for p in rows if key(p) == scope],
                              "capacities": list(map(capacity, (left_values, right_values))),
                              "multiplicities": list(map(profiles, (left_values, right_values)))})
    original_sites = replay.sites_at(physical, independent)
    minimum = [minimum_anchors(tapes, site) for site in original_sites if site.split != "crossed"]
    controls = verify_bound()
    summary = {
        "pooled_scopes": len(pooled_bounds), "tested_cases": len(cases),
        "pooled_cases_with_gains_or_losses": sum(bool(r["changed"]) for r in cases),
        "pooled_viable_cases": sum(r["viable"] for r in cases),
        "row_capacity_histogram": dict(sorted(Counter(r["capacity"] for r in row_bounds.values()).items())),
        "primary_minimum_anchor_additions": {r["setting"][0]: r["min_added_cells"] for r in minimum},
    }
    main.write("anchor_bounds.json", {"summary": summary, "cores": row_bounds, "pools": pooled_bounds,
                                     "pooled_cases": cases, "minimum_additions": minimum,
                                     "finite_controls": controls,
                                     "seconds": perf_counter() - start, "finished_utc": main.utc()})
    print(summary, controls)


if __name__ == "__main__":
    run()
