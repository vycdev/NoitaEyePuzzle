"""Extend the directed support ceiling to repeated glyphs and wider row blocks."""

import argparse
import sys
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from time import perf_counter, process_time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from work.W250.screen import bigrams
from work.W308.framing import dump, load_eye, timestamp
from work.W308.release import WindowRun, verify_variant
from work.W308.support import graph_paths, pair_support, support_summary


ARMS = ((4, True), (5, True), (6, False), (7, False), (8, False))


def paths_with_stock(table, width):
    remaining = table.copy()
    outgoing = defaultdict(list)
    for a, b in table:
        outgoing[a].append(b)

    def rec(order):
        if len(order) == width:
            yield order
            return
        last = order[-1]
        for nxt in outgoing.get(last, ()):
            if remaining[last, nxt]:
                remaining[last, nxt] -= 1
                yield from rec((*order, nxt))
                remaining[last, nxt] += 1

    return {path for first in outgoing for path in rec((first,))}


def reverse_joins(table, width, repeats):
    incoming = defaultdict(list)
    for a, b in table:
        incoming[b].append(a)
    paths = set(table)
    for _ in range(2, width):
        longer = set()
        for path in paths:
            edges = bigrams(path)
            for v in incoming[path[0]]:
                if (repeats and edges[v, path[0]] < table[v, path[0]]) or (not repeats and v not in path):
                    longer.add((v, *path))
        paths = longer
    return paths


def exact_slots(bounds, masks, width):
    return tuple(tuple(i for a, b in panel for i in range(a, b - width + 1, width)
                       if i >= 0 and mask.isdisjoint(range(i, i + width)))
                 for panel, mask in zip(bounds, masks))


def literal_by_width(bodies, starts, width, repeats):
    rows = []
    table = defaultdict(lambda: defaultdict(set))
    for panel, (body, slots) in enumerate(zip(bodies, starts)):
        for pos in slots:
            order = body[pos:pos + width]
            if repeats or len(set(order)) == width:
                key = tuple(sorted(order))
                table[key][panel].add(order)
                rows.append((panel, pos, order))
    paired = pair_support(table)
    direct = defaultdict(set)
    for (a, x, order_a), (b, y, order_b) in combinations(rows, 2):
        if a != b and order_a != order_b and Counter(order_a) == Counter(order_b):
            direct[tuple(sorted(order_a)), a, b].add((order_a, order_b))
    assert {key: set(orders) for key, orders in paired.items()} == direct
    return paired, len(rows), sum(len(set(order)) < width for _, _, order in rows)


def work_arm(bodies, masks, bounds, runs, width, repeats):
    clock = process_time()
    deadline = clock + 240
    slots = exact_slots(bounds, masks, width)
    rough = defaultdict(lambda: defaultdict(set))
    per_run = []
    count = repeats_count = 0
    for panel, (body, spans, selected) in enumerate(zip(bodies, runs, slots)):
        for lo, hi in spans:
            positions = tuple(pos for pos in selected if lo <= pos and pos + width <= hi)
            if not positions:
                continue
            edges = bigrams(body[lo:hi])
            paths = paths_with_stock(edges, width) if repeats else graph_paths(edges, width)
            assert paths == reverse_joins(edges, width, repeats)
            per_run.append((panel, WindowRun(lo, hi, (), positions), paths))
            count += len(paths)
            repeats_count += sum(len(set(order)) < width for order in paths)
            for order in paths:
                rough[tuple(sorted(order))][panel].add(order)
    graph_witnesses = pair_support(rough)
    upper = support_summary(graph_witnesses)
    literal, distinct_or_repeated, observed_repeated = literal_by_width(bodies, slots, width, repeats)
    assert literal.keys() <= graph_witnesses.keys()
    exact = None
    if upper["matching"] >= 2:
        lower_options, upper_options = (defaultdict(lambda: defaultdict(set)) for _ in range(2))
        relevant = defaultdict(set)
        for (_, a, b), alternatives in graph_witnesses.items():
            for x, y in alternatives:
                relevant[a].add(x)
                relevant[b].add(y)
        unknown = []
        certificate = []
        for panel, run, paths in per_run:
            for order in sorted(paths & relevant[panel]):
                key = tuple(sorted(order))
                result = verify_variant(bodies[panel], order, run, deadline) if process_time() <= deadline else None
                if result is None:
                    upper_options[key][panel].add(order)
                    unknown.append([panel, order, run.lo, run.hi])
                elif result:
                    lower_options[key][panel].add(order)
                    upper_options[key][panel].add(order)
                    _, start, trail = result
                    certificate.append([panel, order, start, run.lo, run.hi, trail])
        exact = {"lower": support_summary(pair_support(lower_options)),
                 "upper": support_summary(pair_support(upper_options)),
                 "unresolved": unknown, "certificate": certificate}
        assert literal.keys() <= pair_support(upper_options).keys()
    return {"width": width, "repeats_allowed": repeats, "graph_paths": count, "repeated_graph_paths": repeats_count,
            "slots": tuple(map(len, slots)), "retained_literal_blocks": distinct_or_repeated,
            "repeated_literal_blocks": observed_repeated, "literal": support_summary(literal),
            "graph_upper": upper, "position_support_if_needed": exact, "cpu_seconds": process_time() - clock}


def audit():
    cases = ((0, 1, 0, 1, 2, 0, 2, 1), (0, 1, 2, 3, 0, 1, 3, 2), (3, 1, 2, 0, 1, 0, 3, 2, 3))
    trials = 0
    for run in cases:
        table = bigrams(run)
        labels = sorted(set(run))
        for width in (4, 5, 6, 7, 8):
            direct = {order for order in product(labels, repeat=width)
                      if all(n <= table[e] for e, n in bigrams(order).items())}
            paths = paths_with_stock(table, width)
            assert paths == direct == reverse_joins(table, width, True)
            distinct = graph_paths(table, width)
            assert distinct == {path for path in direct if len(set(path)) == width}
            trials += len(labels) ** width
    return {"tiny_types": len(cases), "ordered_path_checks": trials}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("audit", "eye"))
    stage = parser.parse_args().stage
    opened, start = timestamp(), perf_counter()
    if stage == "audit":
        receipt = audit()
    else:
        bodies, _, masks, runs, bounds, _ = load_eye()
        receipt = {"arms": [work_arm(bodies, masks, bounds, runs, width, repeats)
                            for width, repeats in ARMS]}
        print([(r["width"], r["repeats_allowed"], r["graph_upper"]["matching"],
                r["literal"]["matching"]) for r in receipt["arms"]], flush=True)
    receipt.update(start_utc=opened, end_utc=timestamp(), elapsed_seconds=perf_counter() - start)
    dump(f"neighbors_{stage}", receipt)
    print(stage, receipt["elapsed_seconds"])
