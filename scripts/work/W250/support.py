"""Audit graph-only witness support from the physical rows and separate masks."""

import itertools
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

from work.W056.replay import EYE_INTERVALS, physical_bodies
from work.W250.screen import OUT, dump, timestamp


def edge_masks(bodies):
    """Map edge types to the original run(s) or relaxed panel(s) that contain them."""
    split = defaultdict(int)
    pooled = defaultdict(int)
    boundary = defaultdict(int)
    run_panels = []
    for panel, (body, intervals) in enumerate(zip(bodies, EYE_INTERVALS)):
        occupied = {i for lower, upper in intervals for i in range(lower, upper)}
        active = None
        for i in range(len(body) - 1):
            edge = body[i:i + 2]
            free_left, free_right = i not in occupied, i + 1 not in occupied
            if free_left and free_right:
                if active is None:
                    active = len(run_panels)
                    run_panels.append(panel)
                split[edge] |= 1 << active
                pooled[edge] |= 1 << panel
            else:
                active = None
            if free_left or free_right:
                boundary[edge] |= 1 << panel
    return split, pooled, boundary, run_panels


def project_to_panels(bits, run_panels):
    panel_flags = 0
    while bits:
        least = bits & -bits
        panel_flags |= 1 << run_panels[least.bit_length() - 1]
        bits ^= least
    return panel_flags


def orders_of(labels, edge_flags, run_panels=None):
    for order in itertools.permutations(labels):
        a, b, c = order
        bits = edge_flags.get((a, b), 0) & edge_flags.get((b, c), 0)
        if bits:
            if run_panels is not None:
                bits = project_to_panels(bits, run_panels)
            yield order, tuple(j for j in range(9) if bits & (1 << j))


def matching_number(edges, candidates):
    if not candidates or not edges:
        return 0
    first, *rest = candidates
    optimum = matching_number(edges, rest)
    for other in rest:
        if (min(first, other), max(first, other)) in edges:
            optimum = max(optimum, 1 + matching_number(edges, [v for v in rest if v != other]))
    return optimum


def two_routes(orders):
    """Resolve cross-panel orientation support by ordered products and panel sets."""
    choices = defaultdict(set)
    for (first, panels), (second, other_panels) in itertools.combinations(orders, 2):
        for left, right in itertools.product(panels, other_panels):
            if left < right:
                choices[left, right].add((first, second))
            elif right < left:
                choices[right, left].add((second, first))
    by_panel = defaultdict(list)
    for order, panels in orders:
        for panel in panels:
            by_panel[panel].append(order)
    direct = {}
    for left, right in itertools.combinations(sorted(by_panel), 2):
        different = {(a, b) for a in by_panel[left] for b in by_panel[right] if a != b}
        if different:
            direct[left, right] = different
    assert choices == direct
    return direct


def support(bodies):
    labels = sorted(set(itertools.chain.from_iterable(bodies)))
    assert len(labels) == 83
    split, pooled, boundary, run_panels = edge_masks(bodies)
    layers = {"run": {}, "pooled": {}, "boundary": {}}
    for triple in itertools.combinations(labels, 3):
        for layer, values, units in (
            ("run", split, run_panels), ("pooled", pooled, None), ("boundary", boundary, None)
        ):
            by_order = list(orders_of(triple, values, units))
            for (left, right), order_pairs in two_routes(by_order).items():
                layers[layer][triple, left, right] = sorted(order_pairs)
    result = {}
    previous = set()
    for layer, keys in layers.items():
        assert previous <= keys.keys()
        edges = sorted({(left, right) for _, left, right in keys})
        disjoint = [(a, b) for a, b in itertools.combinations(edges, 2) if not set(a) & set(b)]
        max_matching = matching_number(set(edges), list(range(len(bodies))))
        assert (max_matching >= 2) == bool(disjoint)
        result[layer] = {
            "keys": [{"key": key, "order_pairs": orders} for key, orders in sorted(keys.items())],
            "new_keys": sorted(keys.keys() - previous),
            "panel_pairs": edges, "disjoint_pairings": disjoint, "max_matching": max_matching,
        }
        previous = set(keys)
    return {"sets_tested": len(tuple(itertools.combinations(labels, 3))),
            "orders_per_set": 6, "layers": result}


def main():
    started = timestamp()
    clock = perf_counter()
    bodies = physical_bodies()
    result = support(bodies)
    exact = json.loads((OUT / "exact_eye.json").read_text(encoding="utf-8"))
    exact_keys = {(tuple(labels), a, b) for row in exact["key_lower_bounds"]
                  for labels, a, b in [row["key"]]}
    independent = {row["key"] for row in result["layers"]["run"]["keys"]}
    assert independent == exact_keys
    exact_order_flags = {(row["panel"], tuple(order["order"])) for row in exact["runs"]
                         for order in row["order_occurrences"]}
    replay_order_flags = {(panel, order) for row in result["layers"]["run"]["keys"]
                          for first, second in row["order_pairs"]
                          for panel, order in zip(row["key"][1:], (first, second))}
    assert replay_order_flags == exact_order_flags
    result["verified_run_flags"] = len(exact_order_flags)
    result.update(started_utc=started, finished_utc=timestamp(), elapsed_seconds=perf_counter() - clock)
    dump("support.json", result)
    for name, row in result["layers"].items():
        print(name, len(row["keys"]), Counter((a, b) for _, a, b in
                                              (cell["key"] for cell in row["keys"])),
              row["max_matching"])


if __name__ == "__main__":
    main()
