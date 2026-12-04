"""Pack disjoint local impossibility witnesses for the two original W264 laws."""

import json
import random
from collections import defaultdict
from functools import lru_cache
from itertools import combinations
from time import perf_counter

from replay import load_literal
from screen import REGION_TOYS, RESULT, VISIT_TOYS, bounded_runs, inputs, point, tape, toy_panel


def region_witnesses(points, top):
    result = set()
    for r, x in sorted(points):
        run = tuple((r, x + 2 * j) for j in range(6))
        if not points.issuperset(run):
            continue
        other = 2 * top + 1 - r
        for offset in range(-1, 12, 2):
            neighbor = other, x + offset
            if neighbor in points:
                result.add((run, neighbor))
    return sorted(result)


def row_pair_packing(candidates, top):
    by_column = defaultdict(list)
    for run, neighbor in candidates:
        members = (*run, neighbor)
        col = min(x // 2 for _, x in members)
        mask = sum(1 << (2 * (x // 2 - col) + r - top) for r, x in members)
        by_column[col].append((mask, (run, neighbor)))
    final = max(by_column, default=-1)

    @lru_cache(maxsize=None)
    def best(column, used):
        if column > final:
            return 0
        result = best(column + 1, used >> 2)
        for mask, _ in by_column.get(column, ()):
            if not used & mask:
                result = max(result, 1 + best(column, used | mask))
        return result

    selected = []
    column = used = 0
    while column <= final:
        score = best(column, used)
        if score == best(column + 1, used >> 2):
            column, used = column + 1, used >> 2
            continue
        mask, witness = next((mask, witness) for mask, witness in by_column[column]
                             if not mask & used and score == 1 + best(column, used | mask))
        selected.append(witness)
        used |= mask
    assert len(selected) == best(0, 0)
    return selected


def region_bound(cells):
    by_pair = defaultdict(set)
    for r, x in cells:
        by_pair[r - r % 2].add((r, x))
    result = []
    for top, points in sorted(by_pair.items()):
        candidates = region_witnesses(points, top)
        packing = row_pair_packing(candidates, top)
        result.append({"top": top, "candidates": len(candidates), "witnesses": packing})
    return result


def check_regions(packing, literal):
    seen = set()
    for pair in packing:
        for run, neighbor in pair["witnesses"]:
            assert len(run) == 6 and len({r for r, _ in run}) == 1
            assert all(right[1] - left[1] == 2 for left, right in zip(run, run[1:]))
            assert any(abs(neighbor[0] - r) == abs(neighbor[1] - x) == 1 for r, x in run)
            sites = set(run) | {neighbor}
            assert len(sites) == 7 and sites <= literal.keys() and not seen & sites
            seen |= sites


def visit_intervals(runs):
    intervals = set()
    for i, a in enumerate(runs):
        for j in range(i + 1, len(runs)):
            b = runs[j]
            if a[2] == b[2] and a[1] != b[1]:
                intervals.add((a[0] - 1, b[0] + b[1] + 1, "fixed_length", a[:2], b[:2]))
            elif j == i + 1 and a[1] == b[1]:
                intervals.add((a[0] - 1, b[0] + b[1] + 1, "equal_neighbors", a[:2], b[:2]))
    return intervals


def interval_packing(intervals):
    selected = []
    stop = 0
    for interval in sorted(intervals, key=lambda x: (x[1], x[0], x[2:])):
        if interval[0] >= stop:
            selected.append(interval)
            stop = interval[1]
    return selected


def independent_visit_bound(raw):
    edges = [i for i in range(1, len(raw)) if raw[i - 1] != raw[i]]
    candidate = defaultdict(set)
    for a, first_end in zip(edges, edges[1:]):
        for b, second_end in zip(edges, edges[1:]):
            same_room = raw[a] == raw[b]
            if b >= first_end and ((same_room and first_end - a != second_end - b)
                                  or (first_end == b and first_end - a == second_end - b)):
                candidate[a - 1].add(second_end + 1)
    optimal = [0] * (len(raw) + 1)
    for index in reversed(range(len(raw))):
        optimal[index] = max([optimal[index + 1]] + [1 + optimal[j] for j in candidate[index]])
    return optimal[0], {(i, j) for i in candidate for j in candidate[i]}


def check_visits(intervals, packing, raw):
    optimum, footprints = independent_visit_bound(raw)
    assert optimum == len(packing) and footprints == {(a, b) for a, b, _, _, _ in intervals}
    seen = set()
    for start, stop, rule, (a, alen), (b, blen) in packing:
        assert start == a - 1 and stop == b + blen + 1
        for pos, length in ((a, alen), (b, blen)):
            assert raw[pos - 1] != raw[pos] != raw[pos + length]
            assert len(set(raw[pos:pos + length])) == 1
        if rule == "fixed_length":
            assert raw[a] == raw[b] and alen != blen
        else:
            assert rule == "equal_neighbors" and a + alen == b and alen == blen
        assert seen.isdisjoint(range(start, stop))
        seen.update(range(start, stop))


def brute_region(candidates):
    supports = [set(run) | {adjacent} for run, adjacent in candidates]
    count = 0
    for size in range(1, len(set.union(set(), *supports)) // 7 + 1):
        if any(len(set.union(*packing)) == 7 * size for packing in combinations(supports, size)):
            count = size
    return count


def controls():
    for lines, gap, _, _ in REGION_TOYS:
        cells = toy_panel(lines).cells
        for variant in (cells, {site: d for site, d in cells.items() if site != point(*gap)}):
            observed = region_bound(variant)
            check_regions(observed, variant)
            assert not any(test["witnesses"] for test in observed)
    for specification, gap, replacement in VISIT_TOYS:
        modified = list(specification)
        modified[gap] = (modified[gap][0], replacement)
        for variant in (specification, modified):
            stream = tape(variant)
            intervals = visit_intervals(bounded_runs(stream))
            found = interval_packing(intervals)
            check_visits(intervals, found, stream)
            if variant == specification:
                assert not found
    rng = random.Random(26405)
    layouts = [{point(r, x) for r, length in enumerate((a, b)) for x in range(length)}
               for a in range(9) for b in range(9)]
    layouts.extend({point(r, x) for r in range(2) for x in range(9) if rng.random() < 0.85}
                   for _ in range(24))
    for points in layouts:
        witnesses = region_witnesses(points, 0)
        assert len(row_pair_packing(witnesses, 0)) == brute_region(witnesses)
    for width, expected in ((6, 1), (12, 2), (13, 3)):
        points = {point(r, x) for r in range(2) for x in range(width)}
        assert len(row_pair_packing(region_witnesses(points, 0), 0)) == expected
    return {"region_grid_pairs": len(REGION_TOYS), "visit_tape_pairs": len(VISIT_TOYS),
            "exhaustive_small_packings": len(layouts), "full_width_examples": 3}


def main():
    start = perf_counter()
    calibration = controls()
    pupils, literal = load_literal()
    output = {}
    for panel in inputs():
        regions = region_bound(panel.cells)
        check_regions(regions, pupils[panel.name])
        intervals = visit_intervals(bounded_runs(panel.body()))
        packed = interval_packing(intervals)
        first_pupils = [coords[0] for _, coords, _ in literal[panel.name][1:]]
        raw = [pupils[panel.name][site] for site in first_pupils]
        check_visits(intervals, packed, raw)
        visits = [{"interval": witness, "first_pupil_coordinates": first_pupils[witness[0]:witness[1]]}
                  for witness in packed]
        output[panel.name] = {"region": regions, "region_delete_lower_bound": sum(len(x["witnesses"]) for x in regions),
                              "visit": visits, "visit_candidate_intervals": len(intervals),
                              "visit_substitution_lower_bound": len(visits)}
    totals = {key: sum(panel[key] for panel in output.values())
              for key in ("region_delete_lower_bound", "visit_substitution_lower_bound")}
    result = {"controls": calibration, "panels": output, "totals": totals, "seconds": perf_counter() - start}
    (RESULT / "edit_bounds.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print(json.dumps({"totals": totals, "seconds": result["seconds"]}))


if __name__ == "__main__":
    main()
