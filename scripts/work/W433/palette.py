"""Palette-size exclusions using unions of independently translated supports."""

from itertools import combinations, product
import json
import random
from time import perf_counter, process_time

import model
import replay
from run import (CARRIERS, PANELS, P, RESULTS, SEED, carrier_rows, corpus, observation_edges,
                 save, utc)


def minimum_union(supports, p):
    """Complete prefix branch-and-bound, normalizing the first shift to zero."""
    initial = model.mask_of(set().union(*supports))
    best = model.size(initial)
    full = model.universe(p)
    rotated_rows = []
    for support in supports[1:]:
        raw = model.mask_of(support)
        rotated_rows.append(tuple(((raw << u) | (raw >> (p - u))) & full for u in range(p)))

    visited = 0

    def search(depth, union):
        nonlocal best, visited
        visited += 1
        length = model.size(union)
        if length >= best:
            return
        if depth == len(rotated_rows):
            best = length
            return
        for shifted in rotated_rows[depth]:
            search(depth + 1, union | shifted)

    search(0, model.mask_of(supports[0]))
    return best, visited


def literal_minimum(supports, p):
    """Independent literal complete translation menu, no pruning."""
    alternatives = [[{(s + u) % p for s in row} for u in range(p)] for row in supports[1:]]
    return min(len(supports[0].union(*shifted)) for shifted in product(*alternatives))


def direct_palette_census(supports, p):
    """Tiny oracle enumerating palettes rather than relative shifts."""
    required = supports[0]
    for width in range(len(required), p + 1):
        for complement in combinations(set(range(p)) - required, width - len(required)):
            palette = required | set(complement)
            if all(any(all((s + u) % p in palette for s in row) for u in range(p))
                   for row in supports[1:]):
                return width
    raise AssertionError("Full palette was lost")


def choose_rows(support, number=4):
    return sorted(support, key=lambda d: (-len(support[d]), d))[:number]


def compare_rows(support, number=4):
    differences = choose_rows(support, number)
    selected = [support[d] for d in differences]
    rows = []
    for k in range(1, len(selected) + 1):
        best, searched = minimum_union(selected[:k], P)
        assert best == literal_minimum(selected[:k], P)
        rows.append({"differences": differences[:k], "support_sizes": list(map(len, selected[:k])),
                     "minimum_union": best, "branch_nodes": searched,
                     "unpruned_combinations": P ** (k - 1)})
    return rows


def tiny_trials():
    cases = 0
    rng = random.Random(SEED + 4)
    for p in (3, 5):
        sets = [set(model.values(mask)) for mask in range(1, model.universe(p) + 1)]
        for dims in (2, 3, 4):
            configs = product(sets, repeat=dims) if dims == 2 else (
                tuple(rng.choice(sets) for _ in range(dims)) for _ in range(64))
            for supports in configs:
                a, _ = minimum_union(supports, p)
                assert a == literal_minimum(supports, p) == direct_palette_census(supports, p)
                cases += 1
    return cases


def plant_trials():
    plants = json.loads((RESULTS / "plants.json").read_text())["positive_cases"]
    placed = []
    for case in plants:
        for trim in range(2):
            support = model.supports(observation_edges(case["packet"], trim), P)
            selected = choose_rows(support)
            minimum, _ = minimum_union([support[d] for d in selected], P)
            assert minimum <= case["width"]
            inverse = [case["theta"].index(d) for d in range(P)]
            union = {(s + inverse[d]) % P for d in selected for s in support[d]}
            assert minimum <= len(union) and union <= set(range(case["width"]))
            placed.append({"case": case["sha256"], "trim": trim, "supplied_width": case["width"],
                           "relaxed_minimum": minimum, "generating_union_size": len(union)})
    return placed


def main():
    start, wall, cpu = utc(), perf_counter(), process_time()
    tiny = tiny_trials()
    plants = plant_trials()
    csv_rows = carrier_rows()
    messages = json.loads(CARRIERS[0].read_text())["messages"]
    physical = replay.read_eyes(messages, corpus.NAMES, csv_rows)
    packet = [[tri["value"] for tri in panel[1:]] for panel in physical]
    results = []
    for trim in range(2):
        all_edges = observation_edges(packet, trim)
        for omit in (-1, *range(len(PANELS))):
            edges = [edge for edge in all_edges if edge[0] != omit]
            support = model.supports(edges, P)
            counted = replay.counted_support([b for i, b in enumerate(packet) if i != omit], trim, P)
            assert support == {d: set(row) for d, row in counted.items()}
            minima = compare_rows(support)
            sources = {}
            for d in minima[-1]["differences"]:
                observed = {}
                for edge in edges:
                    _, _, s, t = edge
                    if (t - s) % P == d and s not in observed:
                        observed[s] = replay.physical_edge(physical, edge, PANELS)
                assert set(observed) == support[d]
                sources[d] = observed
            result = {"trim": trim, "omit": None if omit == -1 else PANELS[omit],
                      "minima": minima, "physical_predecessors": sources}
            results.append(result)
            if omit == -1:
                print("full", trim, [(row["differences"], row["minimum_union"]) for row in minima])
    for trim in range(2):
        print("omissions", trim, [row["minima"][-1]["minimum_union"] for row in results
                                  if row["trim"] == trim and row["omit"] is not None])
    save("palette.json", {"tiny_cases": tiny, "positive_replays": plants, "tiny_seed": SEED + 4,
                          "scopes": results, "start": start, "end": utc(),
                          "seconds": perf_counter() - wall, "cpu_seconds": process_time() - cpu})


if __name__ == "__main__":
    main()
