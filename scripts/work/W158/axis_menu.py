"""Exhaust independent-coordinate PAM5 charts by parity layout."""

import csv
import json
import resource
import sys
from itertools import combinations, permutations, product
from time import process_time

from scripts.work.W158.pam5 import (
    COMMON, DIGITS, NAMES, OUTPUT, full_grid_witness, read_csv, require, write_json,
)


AXIS_MASKS = tuple(combinations(range(5), 2))
REPRESENTATIVES = tuple(chart for chart in COMMON if chart < tuple(-v for v in chart))
BY_PARITY = tuple(tuple(chart for chart in REPRESENTATIVES
                        if tuple(i for i, v in enumerate(chart) if v % 2) == odds)
                  for odds in AXIS_MASKS)
LAYOUTS = tuple(product(range(10), repeat=3))
KINDS = ("within_row_adjacent", "all_successors", "opposite_parity")
ALL = (1 << 216) - 1
BITS = tuple(product(range(6), repeat=3))
AXIS_SUBSETS = tuple(tuple(sum(1 << i for i, places in enumerate(BITS) if mask & (1 << places[axis]))
                           for mask in range(64)) for axis in range(3))


def diagonal_tables():
    return tuple(tuple(tuple(
        AXIS_SUBSETS[axis][parity_adjacency(charts, a, b)]
        for a in range(5) for b in range(5)
    ) for charts in BY_PARITY) for axis in range(3))


def parity_adjacency(charts, a, b):
    return sum(1 << k for k, chart in enumerate(charts) if abs(chart[a] - chart[b]) == 1)


def physical_rows_from_csv():
    paths = {name: [] for name in NAMES}
    with open("data/derived/trigrams.csv", newline="") as handle:
        for record in csv.DictReader(handle):
            if record["index"] != "0":
                paths[record["message"]].append(int(record["row_pair"]))
    return tuple(paths[name] for name in NAMES)


def digit_indices(first, second):
    return tuple(5 * a + b for a, b in zip(DIGITS[first], DIGITS[second]))


def within_printed_rows(bodies, paths):
    require(tuple(map(len, bodies)) == tuple(map(len, paths)), "Printed row lengths disagree")
    return [tuple(digit_indices(a, b) for i, (a, b) in enumerate(zip(body, body[1:]))
                  if path[i] == path[i + 1])
            for body, path in zip(bodies, paths)]


class Layout:
    def __init__(self, selection, tables):
        self.selection = selection
        self.charts = tuple(BY_PARITY[i] for i in selection)
        self.diagonals = tuple(tables[axis][i] for axis, i in enumerate(selection))
        patterns = tuple(sum((digit in AXIS_MASKS[i]) << bit
                             for bit, (i, digit) in enumerate(zip(selection, digits)))
                         for digits in DIGITS)
        self.pools = tuple(min(bits, 7 ^ bits) for bits in patterns)
        self.patterns = patterns

    def conflict_union(self, pairs):
        x_table, y_table, z_table = self.diagonals
        total = 0
        for x, y, z in pairs:
            total |= x_table[x] & y_table[y] & z_table[z]
            if total == ALL:
                break
        return total

    def full(self, body):
        last = [-1] * 4
        cross_pairs = []
        repeat = False
        for label in body:
            pool = self.pools[label]
            previous = last[pool]
            if previous != -1:
                if label == previous:
                    repeat = True
                elif self.patterns[label] != self.patterns[previous]:
                    cross_pairs.append(digit_indices(previous, label))
            last[pool] = label
        cross_union = self.conflict_union(cross_pairs)
        return (0 if repeat else ALL ^ cross_union), ALL ^ cross_union

    def first_chart(self, mask):
        index = (mask & -mask).bit_length() - 1
        return tuple(self.charts[axis][choice] for axis, choice in enumerate(BITS[index]))


def count_bits(value):
    return bin(value).count("1")


def compatible_masks(layout, bodies, adjacent):
    within = tuple(ALL ^ layout.conflict_union(pairs) for pairs in adjacent)
    full = tuple(layout.full(body) for body in bodies)
    return (within, tuple(x[0] for x in full), tuple(x[1] for x in full))


def intersection(masks):
    result = ALL
    for value in masks:
        result &= value
    return result


def chart_in_layout(charts, tables):
    reps = tuple(min(chart, tuple(-v for v in chart)) for chart in charts)
    odd_masks = tuple(tuple(i for i, v in enumerate(chart) if v % 2) for chart in reps)
    layout = Layout(tuple(AXIS_MASKS.index(mask) for mask in odd_masks), tables)
    places = tuple(options.index(chart) for options, chart in zip(layout.charts, reps))
    return layout, 1 << BITS.index(places)


def verify_axis_controls(tables):
    require(len(REPRESENTATIVES) == 60 and all(len(group) == 6 for group in BY_PARITY),
            "Wrong sign quotient or layout sizes")
    cube_checked = 0
    for cube_index, axes in enumerate(product(AXIS_MASKS, repeat=3)):
        vertices = tuple(25 * a + 5 * b + c for a, b, c in product(*axes))
        pairs = tuple(combinations(vertices, 2))
        selection = LAYOUTS[(451 * cube_index + 127) % len(LAYOUTS)]
        layout = Layout(selection, tables)
        diagonals = layout.conflict_union(digit_indices(a, b) for a, b in pairs)
        for i, charts in enumerate(product(*layout.charts)):
            points = [tuple(chart[d] for chart, d in zip(charts, DIGITS[label]))
                      for label in vertices]
            conflicts = any(sum((a - b) ** 2 for a, b in zip(first, second)) == 3
                            for first, second in combinations(points, 2))
            require(bool(diagonals & (1 << i)) == conflicts, "Subcube diagonal union differs")
            cube_checked += 1

    source = json.loads((OUTPUT / "plants.json").read_text())
    for row in source["plants"]:
        chart = COMMON[row["chart_index"]]
        layout, bit = chart_in_layout((chart,) * 3, tables)
        rule = KINDS.index(row["rule"]) - 1
        require(all(layout.full(body)[rule] & bit for body in row["bodies"]),
                "A base plant failed the independent-axis implementation")

    axes = ((-2, -1, 0, 1, 2), (0, 2, -1, 1, -2), (1, 0, -2, 2, -1))
    inverse = [{level: digit for digit, level in enumerate(chart)} for chart in axes]
    synthetic = tuple(25 * inverse[0][x] + 5 * inverse[1][y] + inverse[2][z]
                      for x, y, z in full_grid_witness())
    layout, bit = chart_in_layout(axes, tables)
    require(all(result & bit for result in layout.full(synthetic)), "Independent-axis plant failed")
    return cube_checked, {"axes": axes, "body": synthetic}


def screen_axis_menu(bodies, row_paths, tables):
    adjacent = within_printed_rows(bodies, row_paths)
    rows = []
    first = {name: None for name in KINDS}
    for selection in LAYOUTS:
        layout = Layout(selection, tables)
        masks = compatible_masks(layout, bodies, adjacent)
        counts = []
        for name, category in zip(KINDS, masks):
            joint = intersection(category)
            counts.append([count_bits(joint), *map(count_bits, category)])
            if joint:
                chart = layout.first_chart(joint)
                if first[name] is None or chart < first[name]:
                    first[name] = chart
        omitted = [count_bits(intersection(masks[0][:i] + masks[0][i + 1:]))
                   for i in range(len(bodies))]
        rows.append([selection, counts, omitted])
    totals = [[8 * sum(row[1][kind][i] for row in rows) for i in range(1 + len(bodies))]
              for kind in range(len(KINDS))]
    leave_out = [8 * sum(row[2][i] for row in rows) for i in range(len(bodies))]
    return rows, totals, leave_out, first


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (900, 901))
    start = process_time()
    tables = diagonal_tables()
    if sys.argv[1:] == ["--controls"]:
        checked, plant = verify_axis_controls(tables)
        receipt = {"subcubes": 1000, "subcube_layout_charts": checked, "base_plants": 16,
                   "independent_axis_plant": plant, "cpu_seconds": process_time() - start}
        write_json("axis_controls.json", receipt)
        print(f"Verified the axis block unions on {checked:,} subcube-chart pairs")
        return
    if sys.argv[1:]:
        raise SystemExit("usage: python3 -B -m scripts.work.W158.axis_menu [--controls]")
    bodies = read_csv()
    rows, totals, leave_out, first = screen_axis_menu(bodies, physical_rows_from_csv(), tables)
    receipt = {
        "modes": KINDS, "panels": NAMES, "full_chart_count": 120 ** 3,
        "representatives_per_layout": 216, "layout_rows": rows,
        "full_chart_passes_joint_then_by_panel": totals,
        "adjacent_full_chart_passes_leaving_one_out": leave_out,
        "first_joint_representative": first, "cpu_seconds": process_time() - start,
    }
    write_json("axis_menu.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "layout_rows"}))


if __name__ == "__main__":
    main()
