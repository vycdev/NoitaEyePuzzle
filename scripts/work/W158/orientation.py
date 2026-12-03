"""Reorder down-pointing triples and test the independent-axis PAM5 menu."""

import csv
import json
import resource
from itertools import permutations
from time import process_time

from scripts.work.W158.axis_menu import (
    ALL, KINDS, LAYOUTS, Layout, chart_in_layout, count_bits, diagonal_tables,
    intersection, within_printed_rows,
)
from scripts.work.W158.pam5 import DIGITS, NAMES, OUTPUT, read_csv, require, write_json


ORDERS = tuple(permutations(range(3)))


def convert(label, order):
    a, b, c = (DIGITS[label][i] for i in order)
    return 25 * a + 5 * b + c


def source_indices(bodies):
    rows = {name: [] for name in NAMES}
    directions = {name: [] for name in NAMES}
    values = {name: [] for name in NAMES}
    with open("data/derived/trigrams.csv", newline="") as handle:
        for record in csv.DictReader(handle):
            if record["index"] == "0":
                continue
            name = record["message"]
            rows[name].append(int(record["row_pair"]))
            require(record["type"] in ("up", "down"), "Invalid triangle orientation")
            directions[name].append(record["type"] == "down")
            values[name].append(int(record["value"]))
    require(tuple(tuple(values[name]) for name in NAMES) == bodies, "Orientation value alignment differs")
    return [rows[name] for name in NAMES], [directions[name] for name in NAMES]


def apply_order(bodies, directions, order):
    substitute = tuple(convert(label, order) for label in range(125))
    return tuple(tuple(substitute[label] if down else label for label, down in zip(body, flags))
                 for body, flags in zip(bodies, directions))


def check_plants(tables):
    source = json.loads((OUTPUT / "axis_controls.json").read_text())["independent_axis_plant"]
    axes = tuple(map(tuple, source["axes"]))
    body = tuple(source["body"])
    directions = tuple(i % 2 != 0 for i in range(len(body)))
    layout, bit = chart_in_layout(axes, tables)
    encoded = []
    for order in ORDERS:
        inverse = tuple(order.index(i) for i in range(3))
        raw = tuple(convert(label, inverse) if down else label for label, down in zip(body, directions))
        corrected, = apply_order((raw,), (directions,), order)
        require(corrected == body, "Down-slot plant failed its exact round trip")
        require(all(compatible & bit for compatible in layout.full(corrected)), "Down-slot plant fails")
        encoded.append(raw)
    return {"axes": axes, "down_flags": directions, "encoded_by_order": encoded}


def screen_order(bodies, adjacent, tables):
    rows = []
    best = [None] * len(KINDS)
    for layout_indices in LAYOUTS:
        layout = Layout(layout_indices, tables)
        after_adjacent = ALL ^ layout.conflict_union(adjacent)
        if after_adjacent:
            per_body = [layout.full(body) for body in bodies]
            masks = [after_adjacent, *[intersection(values) for values in zip(*per_body)]]
            for i, mask in enumerate(masks):
                if mask:
                    first_chart = layout.first_chart(mask)
                    best[i] = first_chart if best[i] is None else min(best[i], first_chart)
            rows.append([count_bits(mask) for mask in masks])
        else:
            rows.append([0, 0, 0])
    counts = [8 * sum(row[mode] for row in rows) for mode in range(len(KINDS))]
    return rows, counts, best


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (900, 901))
    start = process_time()
    tables = diagonal_tables()
    plants = check_plants(tables)
    eyes = read_csv()
    rows, flags = source_indices(eyes)
    results = []
    for order in ORDERS:
        bodies = apply_order(eyes, flags, order)
        adjacent = [pair for panel in within_printed_rows(bodies, rows) for pair in panel]
        require(len(adjacent) == 984, "Unexpected printed-row adjacency count")
        layout_counts, counts, first = screen_order(bodies, adjacent, tables)
        results.append({
            "down_order": order, "layout_counts": layout_counts,
            "full_chart_passes": counts, "first_representatives": first,
        })
        print(order, counts, flush=True)
    write_json("orientation.json", {
        "modes": KINDS, "chart_per_order": 120 ** 3, "order_chart_menu": len(ORDERS) * 120 ** 3,
        "results": results, "plants": plants, "cpu_seconds": process_time() - start,
    })


if __name__ == "__main__":
    main()
