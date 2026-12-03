"""Check printed-row resets and the maximum legal memory age."""

import json
import resource
from itertools import permutations, product
from time import process_time

from scripts.work.W158.axis_menu import ALL, BITS, LAYOUTS, Layout, diagonal_tables, within_printed_rows
from scripts.work.W158.orientation import apply_order, source_indices
from scripts.work.W158.pam5 import (
    DIGITS, OUTPUT, RULES, distance_squared, parity, pool_name, read_csv, require, write_json,
)


def shortest_gaps(bodies, paths, charts):
    points = [tuple(chart[d] for chart, d in zip(charts, digits)) for digits in DIGITS]
    shortest = [None, None]
    for panel, (body, path) in enumerate(zip(bodies, paths)):
        row = None
        last = {}
        for j, (label, row_index) in enumerate(zip(body, path)):
            if row_index != row:
                last.clear()
                row = row_index
            point = points[label]
            pool = pool_name(point)
            if pool in last:
                i, earlier = last[pool]
                squared = distance_squared(earlier, point)
                if squared < 4:
                    witness = [j - i, panel, i, j, squared]
                    for rule in range(1 + (parity(earlier) != parity(point))):
                        if shortest[rule] is None or witness < shortest[rule]:
                            shortest[rule] = witness
            last[pool] = j, point
    return shortest


def chart_representatives(adjacent, tables):
    for indices in LAYOUTS:
        layout = Layout(indices, tables)
        survivors = ALL ^ layout.conflict_union(adjacent)
        while survivors:
            bit = survivors & -survivors
            index = bit.bit_length() - 1
            yield tuple(layout.charts[axis][c] for axis, c in enumerate(BITS[index]))
            survivors ^= bit


def phase_controls(axes):
    inverse = [{level: digit for digit, level in enumerate(chart)} for chart in axes]

    def encode(point):
        a, b, c = (table[level] for table, level in zip(inverse, point))
        return 25 * a + 5 * b + c

    a, b, c = [encode(point) for point in [(0, 0, 0), (1, 1, 1), (0, 0, 1)]]
    fixtures = []
    for order in permutations(range(3)):
        for path, body_labels, expected in (
            ((0, 0), (a, b), 1),
            ((0, 0, 0), (a, c, b), 2),
            ((0, 1), (a, b), None),
        ):
            inverse_order = tuple(order.index(i) for i in range(3))
            encoded = []
            flags = [i % 2 == 1 for i in range(len(path))]
            for label, down in zip(body_labels, flags):
                if down:
                    digits = DIGITS[label]
                    label = sum(5 ** (2 - k) * digits[i] for k, i in enumerate(inverse_order))
                encoded.append(label)
            corrected = apply_order((encoded,), (flags,), order)
            require(corrected == (body_labels,), "Row-memory phase control encoding disagrees")
            gaps = shortest_gaps(corrected, (path,), axes)
            require(all((g[0] if g else None) == expected for g in gaps), "Row-memory control failed")
            fixtures.append({"order": order, "body": encoded, "paths": path,
                             "down": flags, "first_bad_age": expected})
    return fixtures


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (300, 301))
    start = process_time()
    before = json.loads((OUTPUT / "orientation.json").read_text())
    axes = json.loads((OUTPUT / "axis_controls.json").read_text())["independent_axis_plant"]["axes"]
    fixtures = phase_controls(axes)
    bodies = read_csv()
    paths, directions = source_indices(bodies)
    tables = diagonal_tables()
    results = []
    for record in before["results"]:
        order = record["down_order"]
        expected = record["full_chart_passes"][0]
        if expected == 0:
            continue
        corrected = apply_order(bodies, directions, order)
        within = [pair for panel in within_printed_rows(corrected, paths) for pair in panel]
        candidates = sorted(chart_representatives(within, tables))
        require(len(candidates) * 8 == expected, "Wrong number of row-memory candidates")
        for reps in candidates:
            for signs in product((-1, 1), repeat=3):
                charts = tuple(tuple(sign * d for d in chart) for sign, chart in zip(signs, reps))
                witnesses = shortest_gaps(corrected, paths, charts)
                ages = [(witness[0] - 1 if witness else None) for witness in witnesses]
                results.append({"down_order": order, "axes": charts,
                                "first_failures": witnesses, "maximum_age": ages})
    write_json("row_memory.json", {"rules": RULES, "settings": results, "fixtures": fixtures,
                                  "fixture_axes": axes, "cpu_seconds": process_time() - start})
    print(f"Checked {len(results)} orientation settings. Maximum memory age pairs: "
          f"{sorted({tuple(row['maximum_age']) for row in results}, key=str)}")


if __name__ == "__main__":
    main()
