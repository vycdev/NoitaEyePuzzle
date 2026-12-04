"""Check page persistence using independent direction counts in each row slot."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from itertools import accumulate, groupby, product
from math import prod
from pathlib import Path
from time import perf_counter

from extensions import EXTENDED_LAYOUTS
from physical import PANEL_LABELS, load_eyes, triangles
from run import RESULTS, write_receipt

PAGES = tuple(product(range(5), repeat=2))


def interval_demand(start, stop, groups, phase, layout):
    order, selected = layout
    demands = []
    for offset in selected:
        earliest = max(0, (start - phase - offset + 4) // 5)
        limit = min(groups, (stop - phase - offset + 4) // 5)
        counts = []
        for native_slot in range(3):
            wanted_residue = (2 * (order.index(native_slot) - phase - offset)) % 3
            first = earliest + (wanted_residue - earliest) % 3
            counts.append(max(0, (limit - first + 2) // 3))
        demands.append(tuple(counts))
    return tuple(demands)


def site_demands(row_count, path, phase, slots):
    values = [[[0] * 3 for _ in range(2)] for _ in range(row_count)]
    for start in range(phase, len(path) - 4, 5):
        for component, offset in enumerate(slots):
            row, slot = path[start + offset]
            values[row][component][slot] += 1
    return tuple(tuple(map(tuple, row)) for row in values)


def domain(site_counts, available):
    first, second = site_counts
    return frozenset((a, b) for a, b in PAGES if all(
        (needed_a + needed_b <= slot[a]) if a == b else (needed_a <= slot[a] and needed_b <= slot[b])
        for slot, needed_a, needed_b in zip(available, first, second)
    ))


def phase_independent_witnesses(row_sizes, margins):
    witnesses = []
    for row_pair, (size, slot_counts) in enumerate(zip(row_sizes, margins)):
        complete_lower_bound = (3 * size - 4) // 5
        cycles = complete_lower_bound // 3
        minimum_counts = tuple(min(column) for column in zip(*slot_counts))
        if cycles <= 0 or sum(count >= cycles for count in minimum_counts) >= 2:
            continue
        if max(minimum_counts) >= 2 * cycles:
            continue
        witnesses.append({"row_pair": row_pair, "trigrams": size, "full_group_lower_bound": complete_lower_bound,
                          "three_group_cycles": cycles, "slot_direction_counts": slot_counts,
                          "min_counts_per_direction": minimum_counts})
    return witnesses


def analyze(panel):
    full_geometry = triangles(panel.rows)[1:]
    per_row = tuple(tuple(group) for _, group in groupby(full_geometry, key=lambda tri: tri["row_pair"]))
    assert tuple(map(len, per_row)) == panel.geometry.pair_sizes
    stops = (0,) + tuple(accumulate(3 * len(row) for row in per_row))
    physical_margins = []
    for by_csv, row in zip(panel.pairs, per_row):
        slots = tuple(Counter(panel.rows[tri["coordinates"][slot][0]][tri["coordinates"][slot][1]] for tri in row)
                      for slot in range(3))
        from_csv = tuple(Counter(trigram[slot] for trigram in by_csv) for slot in range(3))
        assert slots == from_csv
        physical_margins.append(tuple(tuple(counter[digit] for digit in range(5)) for counter in slots))

    row_sites = tuple(tuple((trigram["coordinates"][slot][0] // 2, slot) for slot in range(3))
                      for trigram in full_geometry)
    result = {}
    for layout in EXTENDED_LAYOUTS:
        order, slots = layout
        path = tuple(trigram[slot] for trigram in row_sites for slot in order)
        settings = []
        for phase in range(5):
            groups, _ = divmod(stops[-1] - phase, 5)
            expected = site_demands(len(per_row), path, phase, slots)
            arithmetic = tuple(interval_demand(a, b, groups, phase, layout) for a, b in zip(stops, stops[1:]))
            assert expected == arithmetic
            row_domains = tuple(domain(required, available) for required, available in zip(expected, physical_margins))
            constant = len(frozenset.intersection(*row_domains))
            changed = 0
            for boundary, stop in enumerate(stops[1:-1], 1):
                cut, remainder = divmod(stop - phase, 5)
                if remainder == 0 and 2 <= cut <= groups - 2:
                    left = frozenset.intersection(*row_domains[:boundary])
                    right = frozenset.intersection(*row_domains[boundary:])
                    changed += len(left) * len(right) - len(left & right)
            settings.append((constant, changed, tuple(map(len, row_domains))))
        result[layout] = settings
    return result, phase_independent_witnesses(panel.geometry.pair_sizes, physical_margins)


def qualify():
    tested = 0
    for lengths in ((3, 3), (3, 6, 9), (12, 12), (15, 15, 24), (75, 78, 78, 48)):
        starts = (0,) + tuple(accumulate(lengths))
        for layout in EXTENDED_LAYOUTS:
            order, slots = layout
            path = tuple((row, slot) for row, length in enumerate(lengths)
                         for _ in range(length // 3) for slot in order)
            for phase in range(5):
                groups = (len(path) - phase) // 5
                expected = site_demands(len(lengths), path, phase, slots)
                actual = tuple(interval_demand(a, b, groups, phase, layout) for a, b in zip(starts, starts[1:]))
                assert expected == actual
                tested += 1
    supply = ((1, 1, 0, 0, 0), (0, 0, 2, 0, 0), (0, 0, 0, 2, 0))
    required = ((1, 0, 0), (1, 0, 0))
    assert domain(required, supply) == frozenset({(0, 1), (1, 0)})
    return {"toy_demands_replayed": tested, "equal_digit_double_demand_check": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=RESULTS)
    args = parser.parse_args()
    start = perf_counter()
    qualification = qualify()
    panels, input_hashes = load_eyes()
    results, witnesses = zip(*(analyze(panel) for panel in panels))
    summaries = []
    for layout in EXTENDED_LAYOUTS:
        settings = tuple(panel[layout] for panel in results)
        counts = tuple((sum(row[0] for row in panel), sum(row[1] for row in panel)) for panel in settings)
        summaries.append({"layout": layout, "counts_by_panel": dict(zip(PANEL_LABELS, counts)),
                          "global_constant": prod(count[0] for count in counts),
                          "global_changed": prod(count[1] for count in counts),
                          "global_either": prod(sum(count) for count in counts), "settings": settings})
    receipt = {"input_sha256": input_hashes, "qualification": qualification,
               "global_policies_either": sum(row["global_either"] for row in summaries),
               "max_panels_one_common_layout": max(sum(sum(count) > 0 for count in row["counts_by_panel"].values())
                                                  for row in summaries),
               "row_demand_problems": sum(len(counts) for row in summaries for panel in row["settings"]
                                          for _, _, counts in panel),
               "phase_independent_certificates": dict(zip(PANEL_LABELS, witnesses)),
               "layouts": summaries, "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    write_receipt("slot_marginals.json", receipt, args.output)
    print(json.dumps({key: value for key, value in receipt.items()
                      if key not in ("layouts", "phase_independent_certificates")}, indent=2))
    print(f"Phase-independent row certificates: {sum(map(len, witnesses))}.")
    print(f"Slot marginal certificates completed in {perf_counter() - start:.3f}s.")


if __name__ == "__main__":
    main()
