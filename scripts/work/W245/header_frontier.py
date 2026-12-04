"""Geometry-only frontier for removing successive shared opening cells."""

import itertools
import json
import signal
import time
from collections import defaultdict

from registered_scan import repeated_distinct, search_registrations, timeout
from replay import audit_corpus, cover_from_diagonals, exhaustive_matching
from screen import PANELS, build_geometry, load_atlas, load_csv, score, write_receipt


def disjoint_core_frontier(records, n_panels):
    report = {}
    for minimum_repeats in (1, 2, 3):
        strongest = {}
        for core, repeats in records:
            if repeats < minimum_repeats:
                continue
            pair = core.first, core.second
            if pair not in strongest or strongest[pair].length < core.length:
                strongest[pair] = core
        pairs = []
        for left, right in itertools.combinations(strongest.values(), 2):
            if len({left.first, left.second, right.first, right.second}) == 4:
                pairs.append((min(left.length, right.length), left, right))
        best = max(pairs, key=lambda row: row[0], default=None)
        floor = None if best is None else best[0]

        independent = None
        for candidate in sorted({core.length for core in strongest.values()}, reverse=True):
            edges = (pair for pair, row in strongest.items() if row.length >= candidate)
            if len(exhaustive_matching(edges, n_panels)) >= 2:
                independent = candidate
                break
        assert floor == independent
        report[minimum_repeats] = {"maximum_common_length": floor,
                                  "witness": None if best is None else [describe(core) for core in best[1:]]}
    return report


def describe(core):
    return [PANELS[core.first], core.start, PANELS[core.second], core.other_start, core.length]


def geometry_frontier(bodies, atlas, records):
    lengths = tuple(map(len, bodies))
    receipt = defaultdict(dict)
    memo = {}
    for repeat_floor, length_floor in itertools.product((1, 2, 3), range(8, 35)):
        selected = tuple(core for core, count in records if core.length >= length_floor and count >= repeat_floor)
        if selected not in memo:
            all_cores = atlas + selected
            shape = build_geometry(lengths, all_cores, selected)
            independent_core, independent_flank, independent_counts = cover_from_diagonals(bodies, selected, all_cores, 8)
            assert set(independent_core) == set(shape.core_cells)
            assert independent_counts == shape.rows
            assert set(independent_flank) == set(shape.flank_cells)
            independent_pairs = {(a, b) for a, i, b, j in independent_flank
                                 if (a, i + 1, b, j + 1) in independent_flank}
            possible, _, pairs = score(set(shape.flank_cells))
            assert pairs == exhaustive_matching(independent_pairs, len(bodies))
            memo[selected] = {"registrations": len(selected), "flank_cells": possible[1], "matching": possible[0],
                              "pairs": [[PANELS[a], PANELS[b]] for a, b in pairs]}
        receipt[repeat_floor][length_floor] = memo[selected]
    result = {}
    for repeat_floor, entries in receipt.items():
        grades = [length for length, values in entries.items() if values["matching"] >= 2]
        strongest = max(grades, default=None)
        result[repeat_floor] = {"power_at_length_floors": grades, "strongest": strongest,
                                "strongest_geometry": None if strongest is None else entries[strongest],
                                "length_12": entries[12], "length_25": entries[25]}
    return result


def constructive_trace(bodies, cut):
    # W160's independently reconstructed 14-cell E3/W3 registration.
    a, i, b, j, length = 4, 23, 5, 22, 14
    trim = max(0, cut - i, cut - j)
    left = bodies[a][i + trim:i + length]
    right = bodies[b][j + trim:j + length]
    classes = defaultdict(list)
    for offset, label in enumerate(left):
        classes[label].append(offset)
    retained_repeats = [pos for pos in classes.values() if len(pos) > 1]
    assert len(retained_repeats) == repeated_distinct(right)
    assert all((left[p] == left[q]) == (right[p] == right[q])
               for p, q in itertools.combinations(range(len(left)), 2))
    return {"span": [PANELS[a], i + trim, PANELS[b], j + trim, length - trim],
            "repeat_positions": [[[i + trim + k for k in ranks], [j + trim + k for k in ranks]]
                                 for ranks in retained_repeats]}


def main():
    started = time.monotonic()
    signal.signal(signal.SIGALRM, timeout)
    signal.setitimer(signal.ITIMER_REAL, 900)
    receipt = {"cuts": {}}
    try:
        values, metadata = load_csv()
        bodies, count = audit_corpus(values, metadata)
        receipt["triangles_verified"] = count
        atlas = load_atlas()
        for cut in range(25):
            records, _ = search_registrations(bodies, cut=cut, length_floor=1, repeat_floor=1)
            receipt["cuts"][cut] = {
                "core_strength": disjoint_core_frontier(records, len(bodies)),
                "masked_flank_strength": geometry_frontier(bodies, atlas, records),
                "constructive_E3_W3": constructive_trace(bodies, cut),
            }
    except TimeoutError as error:
        receipt["cap"] = str(error)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        write_receipt("header_frontier.json", receipt)
    chosen = {}
    for cut in (0, 20, 22, 23, 24):
        if cut not in receipt["cuts"]:
            continue
        cut_row = receipt["cuts"][cut]
        chosen[cut] = {"repeat_floor_2_cores": cut_row["core_strength"][2],
                       "repeat_floor_2_flanks": cut_row["masked_flank_strength"][2],
                       "constructive_E3_W3": cut_row["constructive_E3_W3"]}
    print(json.dumps(chosen))
    print(f"Wall time {time.monotonic() - started:.3f}s")


if __name__ == "__main__":
    main()
