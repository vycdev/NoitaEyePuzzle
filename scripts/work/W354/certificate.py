"""Compress the W354 width exclusions into checked physical cell certificates."""

import json
import math
import random
import time
from itertools import combinations

from replay import occupied, verify_producer
from screen import CAPS, PERIODS, RESULTS, inputs, set_cpu_limit, utc, write_receipt

SEED = 202612053543
BUDGET = 180


def pair_tables(tapes, targets):
    tables = []
    for panel, tape in enumerate(tapes):
        edges = []
        for i, j in combinations(range(len(tape)), 2):
            gap = abs(tape[i] - tape[j])
            mask = sum(1 << k for k, (p, target) in enumerate(targets)
                       if gap >= target and (j - i) % p == 0)
            if mask:
                edges.append(((panel, i + 1), (panel, j + 1), mask))
        tables.append(edges)
    return tables


def cheaper(store, mask, cells):
    prior = store.get(mask)
    if prior is None or (len(cells), cells) < (len(prior), prior):
        store[mask] = cells


def panel_dp(tables, target_count):
    total = {0: ()}
    tried = 0
    for edges in tables:
        cells = sorted({cell for a, b, _ in edges for cell in (a, b)})
        cell_bit = {cell: 1 << k for k, cell in enumerate(cells)}
        indexed = [(cell_bit[a] | cell_bit[b], mask) for a, b, mask in edges]
        options = {0: ()}
        for selected in range(1, 1 << len(cells)):
            tried += 1
            coverage = 0
            for vertices, mask in indexed:
                if selected & vertices == vertices:
                    coverage |= mask
            if coverage:
                cheaper(options, coverage,
                        tuple(cell for cell in cells if selected & cell_bit[cell]))
        merged = {}
        for old_mask, old_cells in total.items():
            for mask, selected in options.items():
                cheaper(merged, old_mask | mask, old_cells + selected)
        total = merged
    return total.get((1 << target_count) - 1), tried


def pair_search(tapes, targets):
    """Choose one witness edge per uncovered target in restrictive-first order."""
    pairs = []
    for period, gap in targets:
        candidates = set()
        for panel, tape in enumerate(tapes):
            for residue in range(period):
                bucket = list(enumerate(tape, 1))[residue::period]
                for (i, a), (j, b) in combinations(bucket, 2):
                    if abs(a - b) >= gap:
                        candidates.add(frozenset(((panel, i), (panel, j))))
        if not candidates:
            return None, 0
        pairs.append(tuple(sorted(candidates, key=lambda pair: sorted(pair))))
    pairs.sort(key=len)
    seen = set()
    best = None

    def visit(selected):
        nonlocal best
        if selected in seen or (best is not None and len(selected) >= len(best)):
            return
        seen.add(selected)
        for candidates in pairs:
            if not any(pair <= selected for pair in candidates):
                for pair in sorted(candidates, key=lambda edge: len(edge - selected)):
                    visit(selected | pair)
                return
        best = selected

    visit(frozenset())
    return best, len(seen)


def literal_coverage(tapes, cells, targets):
    return all(any(i == j and (x - y) % period == 0
                   and abs(tapes[i][x - 1] - tapes[j][y - 1]) >= gap
                   for (i, x), (j, y) in combinations(cells, 2))
               for period, gap in targets)


def tiny_controls():
    rng = random.Random(SEED)
    impossible = 0
    for _ in range(192):
        tapes = [tuple(rng.randrange(5) for _ in range(rng.randrange(2, 6)))
                 for _ in range(rng.randrange(1, 3))]
        targets = [(period, rng.randrange(1, 5))
                   for period in range(2, rng.randrange(3, 5))]
        cells = [(panel, idx) for panel, tape in enumerate(tapes)
                 for idx in range(1, len(tape) + 1)]
        expected = next((size for size in range(len(cells) + 1)
                         if any(literal_coverage(tapes, sample, targets)
                                for sample in combinations(cells, size))), None)
        impossible += expected is None
        dynamic, _ = panel_dp(pair_tables(tapes, targets), len(targets))
        search, _ = pair_search(tapes, targets)
        assert (len(dynamic) if dynamic is not None else None) == expected
        assert (len(search) if search is not None else None) == expected
        if expected is not None:
            assert literal_coverage(tapes, dynamic, targets)
            assert literal_coverage(tapes, search, targets)
    return {"cases": 192, "impossible": impossible}


def triple_screen(tapes, physical, cap):
    targets = [(p, cap) for p in PERIODS]
    required = (1 << len(targets)) - 1
    tables = pair_tables(tapes, targets)
    found = set()
    for panel, (tape, edges) in enumerate(zip(tapes, tables)):
        masks = {(a[1], b[1]): mask for a, b, mask in edges}
        for i, j, k in combinations(range(1, len(tape) + 1), 3):
            if masks.get((i, j), 0) | masks.get((i, k), 0) | masks.get((j, k), 0) == required:
                found.add((panel, i, j, k))

    replay = set()
    for panel, tape in enumerate(physical):
        for i in range(1, len(tape) + 1):
            for j in range(i + 10, len(tape) + 1, 10):
                if abs(tape[i - 1] - tape[j - 1]) < cap:
                    continue
                for k in range(1, len(tape) + 1):
                    if k in (i, j):
                        continue
                    parts = ((panel, i), (panel, j), (panel, k))
                    if literal_coverage(physical, parts, targets):
                        replay.add((panel, *sorted((i, j, k))))
    assert replay == found
    longest_separation = max(map(len, physical)) - 1
    lcm = math.lcm(*PERIODS)
    assert longest_separation < lcm
    result = {"cap": cap, "triple_count": len(found), "minimum_pair_separation": lcm}
    if found:
        panel, *positions = min(found)
        result["minimum_cells"] = 3
        result["cells"] = [(panel, cell, physical[panel][cell - 1]) for cell in positions]
    else:
        result["minimum_cells"] = "UNKNOWN"
        result["period_pairs"] = [
            next((a, b) for edges in tables for a, b, mask in edges if mask & (1 << index))
            for index in range(len(targets))
        ]
    return result


def common_pair(tapes, period, minimum):
    for phase, cells in enumerate(occupied(tapes, period, (0,) * len(tapes))):
        for lo, hi in combinations(sorted(cells), 2):
            if hi[0] - lo[0] >= minimum - 1:
                return phase, lo, hi
    raise AssertionError("common lower bound has no physical witness")


def exact_certificates(tapes, physical, main_receipt):
    targets = [(row["period"], row["independent"]["minimum"] - 1) for row in main_receipt]
    tables = pair_tables(tapes, targets)
    chosen, dp_total = panel_dp(tables, len(targets))
    alternative, graph_total = pair_search(physical, targets)
    assert len(chosen) == len(alternative) and literal_coverage(physical, chosen, targets)
    evidence = []
    for index, row in enumerate(main_receipt):
        period, gap = targets[index]
        a, b = next((a, b) for edges in tables for a, b, mask in edges
                    if a in chosen and b in chosen and mask & (1 << index))
        assert a[0] == b[0] and (b[1] - a[1]) % period == 0
        actual_gap = abs(physical[a[0]][a[1] - 1] - physical[b[0]][b[1] - 1])
        assert actual_gap >= gap
        phase, lo, hi = common_pair(tapes, period, row["common"]["minimum"])
        common_proof = {"proof": [((0,) * len(tapes), phase, lo, hi)]}
        assert verify_producer(physical, period, row["common"]["minimum"] - 1,
                               True, common_proof) == 1
        witnesses = {}
        for arm in ("common", "independent"):
            item = row[arm]
            decision = {
                "starts": item["best_starts"],
                "phases": [tuple(tuple(cell) for cell in pair) if pair else None
                           for pair in item["best_phases"]],
            }
            verify_producer(physical, period, item["minimum"], arm == "common", decision)
            witnesses[arm] = {"minimum": item["minimum"], **decision}
        evidence.append({
            "period": period, "free_origin_lower_pair": [a, b], "rank_gap": actual_gap,
            "common_lower_pair": [phase, lo, hi], "upper_witnesses": witnesses,
        })
    return {"minimum_cells": len(chosen), "cells": [(a, b, physical[a][b - 1]) for a, b in chosen],
            "local_subsets_checked": dp_total, "independent_states": graph_total,
            "bounds": evidence}


def main():
    start = utc()
    cpu_start = time.process_time()
    wall_start = time.monotonic()
    set_cpu_limit(BUDGET)
    tiny = tiny_controls()
    receipt = json.loads((RESULTS / "main.json").read_text())
    tapes, physical, _, hashes, _ = inputs()
    assert hashes == receipt["inputs"]
    triples = [triple_screen(tapes, physical, cap) for cap in CAPS]
    exact = exact_certificates(tapes, physical, receipt["eye"])
    data = {"started_utc": start, "finished_utc": utc(),
            "cpu_seconds": time.process_time() - cpu_start,
            "wall_seconds": time.monotonic() - wall_start, "seed": SEED,
            "budget_cpu": BUDGET, "tiny": tiny, "triples": triples, "exact": exact}
    print(write_receipt("compact_certificate.json", data))
    print("triples:", triples)
    print("minimum cells for all exact lower bounds:", exact["minimum_cells"], exact["cells"])
    print(f"{data['cpu_seconds']:.3f} CPU s / {data['wall_seconds']:.3f} wall s")


if __name__ == "__main__":
    main()
