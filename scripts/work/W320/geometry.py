#!/usr/bin/env python3
"""Check necessary repeated-window geometry without fitting glyph charts."""

import itertools
import json
import random
import time
from collections import defaultdict

from free import conditional_null, make_free_plant
from replay import physical_eyes
from replicated import choose_source, repeats
from screen import BODY_NAMES, INPUT, ORDERS, ROOT, SEED, load_eyes
from shorter import WORDS


OUT = ROOT / "results/work/W320/geometry.json"
HEAD_LENGTHS = tuple(map(len, WORDS[:3]))
TAIL_LENGTHS = tuple(map(len, WORDS[3:]))
WIDTHS = sorted(set(HEAD_LENGTHS + TAIL_LENGTHS))


def primary_edges(bodies):
    repeated = repeats(bodies, WIDTHS)
    starts = defaultdict(list)
    ends = defaultdict(list)
    for width, sequences in repeated.items():
        for glyphs, coordinates in sequences.items():
            uniqueness = len(set(glyphs))
            for ((a, at), (b, bt)) in itertools.combinations(coordinates, 2):
                if uniqueness == width:
                    starts[width, a, b].append((at[0], bt[0]))
                if uniqueness >= width - 1:
                    ends[width, a, b].append((at[1], bt[1], uniqueness))
    result = []
    for h in HEAD_LENGTHS:
        row = []
        for k, t in enumerate(TAIL_LENGTHS):
            minimum = t - int(k == 2)
            row.append({
                (a, b) for a, b in itertools.combinations(range(len(bodies)), 2)
                if any(x + h <= u and y + h <= v and distinct >= minimum
                       for (x, y), (u, v, distinct) in itertools.product(starts[h, a, b], ends[t, a, b]))
            })
        result.append(row)
    return result


def explicit_occurrences(body, width, minimum):
    locations = defaultdict(list)
    for left in range(len(body) - width + 1):
        phrase = body[left:left + width]
        if len(set(phrase)) >= minimum:
            locations[phrase].append(left)
    return locations


def explicit_edges(bodies):
    openings = {(i, width): explicit_occurrences(b, width, width)
                for i, b in enumerate(bodies) for width in set(HEAD_LENGTHS)}
    endings = {(i, k): explicit_occurrences(b, width, width - int(k == 2))
               for i, b in enumerate(bodies) for k, width in enumerate(TAIL_LENGTHS)}
    result = [[set() for _ in TAIL_LENGTHS] for _ in HEAD_LENGTHS]
    for a, b in itertools.combinations(range(len(bodies)), 2):
        for r, h in enumerate(HEAD_LENGTHS):
            ah, bh = openings[a, h], openings[b, h]
            head = [(x, y) for shared in ah.keys() & bh.keys() for x, y in itertools.product(ah[shared], bh[shared])]
            for formula in range(len(TAIL_LENGTHS)):
                at, bt = endings[a, formula], endings[b, formula]
                tail = [(u, v) for shared in at.keys() & bt.keys()
                        for u, v in itertools.product(at[shared], bt[shared])]
                if any(y >= x + h and v >= u + h for (x, u), (y, v) in itertools.product(head, tail)):
                    result[r][formula].add((a, b))
    return result


def run_geometry(bodies):
    edges = primary_edges(bodies)
    assert edges == explicit_edges(bodies)
    orders = []
    for order in ORDERS:
        eligible = [sorted(edges[rank][formula]) for rank, formula in enumerate(order)]
        bound = 0
        one = None
        for layout in itertools.product(*eligible):
            if len(set().union(*layout)) == 6:
                bound += 1
                if one is None:
                    one = layout
        orders.append({"three_disjoint_edges": bound, "first": one})
    return {"body_pairs": [[sorted(x) for x in rank] for rank in edges], "orders": orders}


def main():
    begun = time.process_time()
    rng = random.Random(SEED + 12)
    controls = []
    for i in range(24):
        _, forms = choose_source(rng)
        order_id = i % len(ORDERS)
        bodies, _, count = make_free_plant(rng, "shared", i + 2, ORDERS[order_id],
                                           forms[:3], forms[3:], min_gap=1)
        control = run_geometry(bodies)
        assert control["orders"][order_id]["three_disjoint_edges"] > 0
        controls.append({"injected_order_id": order_id, "injected_field_cells": count,
                         "counts": [o["three_disjoint_edges"] for o in control["orders"]]})
    raw = INPUT.read_bytes()
    eyes = tuple(load_eyes(raw).values())
    assert eyes == physical_eyes(raw)
    eye = run_geometry(eyes)
    rng = random.Random(SEED + 13)
    null = []
    for _ in range(399):
        packet, mobility = conditional_null(eyes, rng)
        result = run_geometry(packet)
        null.append([max(r["three_disjoint_edges"] for r in result["orders"]), *mobility])
    recorded = {
        "body_names": BODY_NAMES,
        "head_minima": HEAD_LENGTHS,
        "tail_minima": TAIL_LENGTHS,
        "eye": eye,
        "controls": controls,
        "null_columns": ["max_packing_count_by_order", "changed_cells", "mutable_cells", "fixed_labels"],
        "null": null, "cpu_seconds": time.process_time() - begun,
    }
    OUT.write_text(json.dumps(recorded, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"eye_orders": eye["orders"], "null_positive_count": sum(r[0] > 0 for r in null),
                      "cpu_seconds": recorded["cpu_seconds"]}))


if __name__ == "__main__":
    main()
