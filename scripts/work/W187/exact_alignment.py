"""Exhaust the relative rotations and check local-pattern and holdout support."""

import json
from collections import Counter
from fractions import Fraction
from functools import reduce
from itertools import combinations, product
from math import comb
from operator import or_
from time import perf_counter

from followup import eligible_masks, partition
from overlap import EAST, INPUT, NAMES, PLANTS, RESULT, extract, global_bins
from replay import bins, histogram, load_layout


WIDTH, SCALE = 15, 6
OUT = RESULT.parent / "exact_alignment.json"


def direct_rotations(rows):
    east, west = partition(rows, EAST)
    pooled, emap, wmap = [global_bins(group, 8) for group in (rows, east, west)]
    pooled_left = [[1 << pooled[v] for v in panel[:WIDTH]] for panel in east]
    pooled_right = [[1 << pooled[v] for v in panel[:WIDTH]] for panel in west]
    side_left = [[1 << emap[v] for v in panel[:WIDTH]] for panel in east]
    side_right = [[1 << wmap[v] for v in panel[:WIDTH]] for panel in west]
    table = [[0] * 8 for _ in range(8)]
    for a, b in product(range(1, 8), repeat=2):
        table[a][b] = SCALE * bin(a & b).count("1") // bin(a | b).count("1")

    def rotate(panel, start):
        return panel[start:] + panel[:start]

    def masks(panels, offsets):
        values = zip(*(rotate(panel, offset) for panel, offset in zip(panels, offsets)))
        return [reduce(or_, column) for column in values]

    west_cases = [(masks(pooled_right, offsets), masks(side_right, offsets))
                  for offsets in product(range(WIDTH), repeat=2)]
    counts = [Counter() for _ in range(4)]
    observed = None
    for tail in product(range(WIDTH), repeat=3):
        offsets = (0, *tail)
        east_pooled = masks(pooled_left, offsets)
        east_side = masks(side_left, offsets)
        landscape = [rotate(panel[:WIDTH], shift) for panel, shift in zip(east, offsets)]
        local = sum(SCALE if len(set(values)) <= 2 else SCALE // 2 for values in zip(*landscape))
        pool_lookup = [table[mask] for mask in east_pooled]
        side_lookup = [table[mask] for mask in east_side]
        for i, (w_pool, w_side) in enumerate(west_cases):
            p = sum(lookup[mask] for lookup, mask in zip(pool_lookup, w_pool))
            g = sum(lookup[mask] for lookup, mask in zip(side_lookup, w_side)) - p
            c = local - p
            values = (p, g, c, max(g, c))
            if tail == (0, 0, 0) and i == 0:
                observed = values
            for histogram_index, value in enumerate(values):
                counts[histogram_index][value] += 1
    return observed, counts


def packed_rotations(rows):
    """Use W4 as the anchor and count the 15 W3 phases in parallel in a Python int."""
    east = [row for i, row in enumerate(rows) if row and i in (0, 2, 4, 6, 8)]
    moving, anchor = [row for i, row in enumerate(rows) if row and i in (1, 3, 5, 7)]
    a = [bins(histogram(sum(group, []), 25), 8) for group in (rows, east, [moving, anchor])]
    code = [frozenset(bin_id for bin_id in range(3) if bitset & 1 << bin_id) for bitset in range(8)]
    table = [[int(Fraction(SCALE * len(e & w), len(e | w))) if e | w else 0 for w in code] for e in code]
    packed_maps = []
    for chart in (a[0], a[2]):
        packed_maps.append([[sum(table[mask][(1 << chart[anchor[col]]) | (1 << chart[moving[(col + phase) % WIDTH]])]
                                 << (7 * phase) for phase in range(WIDTH)) for mask in range(8)]
                            for col in range(WIDTH)])
    east_rot = [[[(panel[(col + phase) % WIDTH], 1 << a[0][panel[(col + phase) % WIDTH]],
                   1 << a[1][panel[(col + phase) % WIDTH]]) for col in range(WIDTH)]
                 for phase in range(WIDTH)] for panel in east]
    counts = [Counter() for _ in range(4)]
    observed = None
    for i, profiles in enumerate(product(*east_rot)):
        pool_word = side_word = local = 0
        for col, entries in enumerate(zip(*profiles)):
            raw, shared, separate = zip(*entries)
            local += SCALE if len(set(raw)) < 3 else SCALE // 2
            x, y, z, t = shared
            pool_word += packed_maps[0][col][x | y | z | t]
            x, y, z, t = separate
            side_word += packed_maps[1][col][x | y | z | t]
        for phase in range(WIDTH):
            p = pool_word & 127
            g = (side_word & 127) - p
            c = local - p
            scores = (p, g, c, max(g, c))
            if i == 0 and phase == 0:
                observed = scores
            for which, value in enumerate(scores):
                counts[which][value] += 1
            pool_word >>= 7
            side_word >>= 7
    return observed, counts


def diversity_distribution(rows):
    columns = [list(c) for c in zip(*(row for row in rows if row))]
    ways = [sum(len(set(four)) <= 2 for four in combinations(values, 4)) for values in columns]
    for values, expected in zip(columns, ways):
        marks = list(Counter(values).values())
        single = sum(comb(n, 4) for n in marks)
        double = sum(comb(m, used) * comb(n, 4 - used)
                     for m, n in combinations(marks, 2) for used in range(1, 4))
        assert single + double == expected
    mass = [1]
    all_selections = comb(6, 4)
    for good in ways:
        mass = [a + b for a, b in zip([m * (all_selections - good) for m in mass] + [0],
                                      [0] + [m * good for m in mass])]
    assert sum(mass) == all_selections ** WIDTH

    def statistic(panels):
        return sum(len({panel[col] for panel in panels}) < 3 for col in range(WIDTH))

    actual = statistic(partition(rows, EAST)[0])
    physical = [statistic(partition(rows, assignment)[0]) for assignment, _ in eligible_masks(rows)]
    one_tail = min(sum(mass[:actual + 1]), sum(mass[actual:]))
    return {"physical_compact_columns": actual, "per_column_ways": ways,
            "independent_column_pmf_counts": mass, "independent_column_two_sided_p": str(min(1, Fraction(2 * one_tail, sum(mass)))),
            "fixed_panel_pmf_counts": Counter(physical),
            "fixed_panel_two_sided_p": str(min(1, Fraction(2 * min(sum(x <= actual for x in physical),
                                                                   sum(x >= actual for x in physical)), len(physical))))}


def supported_transfer(rows, order, independent=False):
    east, west = partition(rows, order)
    result = Counter()
    for e, w in product(range(len(east)), range(len(west))):
        training = (east[:e] + east[e + 1:], west[:w] + west[w + 1:])
        for col in range(WIDTH):
            ec, wc = [[panel[col] for panel in side] for side in training]
            a, b = east[e][col], west[w][col]
            for name, known_a, known_b in (("side", ec, wc), ("pooled", ec + wc, ec + wc)):
                if independent:
                    # In this design the local West chart has one observed value, always high.
                    left, right = [bins(histogram(values, 25), 2) for values in (known_a, known_b)]
                    bins_agree = left[a] == right[b]
                else:
                    left, right = [sorted(set(values), key=lambda mark: (-values.count(mark), mark))
                                   for values in (known_a, known_b)]
                    bins_agree = a in left and b in right and left.index(a) // 2 == right.index(b) // 2
                both = a in known_a and b in known_b
                result[name + "_known"] += both
                result[name + "_matched"] += both and bins_agree
                result[name + "_both_unseen"] += a not in known_a and b not in known_b
    return result


def no_fallback(rows, independent_rows):
    observed = supported_transfer(rows, EAST)
    gain = observed["side_matched"] - observed["pooled_matched"]
    cutoff_rank = 0
    cases = []
    for east, multiplicity in eligible_masks(rows):
        case = supported_transfer(rows, east)
        assert case == supported_transfer(independent_rows, east, independent=True)
        cutoff_rank += multiplicity * (case["side_matched"] - case["pooled_matched"] >= gain)
        cases.append([list(east), dict(case)])
    return {"counts": observed, "gain": str(Fraction(gain, 120)), "inclusive_rank": cutoff_rank, "cases": cases}


def main():
    start = perf_counter()
    layout, values, _, _, _, _ = load_layout((8,))
    primary_layout, primary_values, _ = extract(json.loads(INPUT.read_text())["messages"], (8,))
    eye = primary_values[8]
    independent_eye = [values[name][8] for name in NAMES]
    assert eye == independent_eye
    offset_actual, counts = direct_rotations(eye)
    packed_actual, independent_counts = packed_rotations(independent_eye)
    assert offset_actual == packed_actual and counts == independent_counts
    assert all(sum(count.values()) == WIDTH ** 5 for count in counts)
    primary = json.loads(RESULT.read_text())["eye"]["8"]["physical"]
    p, g, c, maximum = [Fraction(value, WIDTH * SCALE) for value in offset_actual]
    assert p == Fraction(primary["averages"]["pooled_8"])
    assert (g, c) == tuple(Fraction(primary["gains"][name]) for name in ("side_global", "side_column"))
    assert maximum == Fraction(primary["maximum_gain"])
    controls = {"eye": no_fallback(eye, independent_eye)}
    for label, fixture in json.loads(PLANTS.read_text()).items():
        rows = fixture["rows"]
        band = [[rows[n][8][col] * 5 + rows[n][9][col] for col in primary_layout[8][i]] for i, n in enumerate(NAMES)]
        check = [[int(f"{rows[n][8][col]}{rows[n][9][col]}", 5) for col in layout[n][8]] for n in NAMES]
        controls[label] = no_fallback(band, check)
    upper = sum(n for value, n in counts[-1].items() if value >= offset_actual[-1])
    out = {"rotation": {"observed_steps_of_1_over_90": offset_actual, "orbits": WIDTH ** 5,
                        "upper_tail": upper, "p_exact": str(Fraction(upper, WIDTH ** 5)), "histograms": counts},
           "side_diversity": diversity_distribution(eye), "transfer_both_known": controls,
           "runtime_seconds": perf_counter() - start}
    OUT.write_text(json.dumps(out, separators=(",", ":")) + "\n")
    print("Rotation orbits and upper tail", WIDTH ** 5, upper)
    print("Time", out["runtime_seconds"])


if __name__ == "__main__":
    main()
