"""Pack disjoint physical contradictions to lower-bound chart alterations."""

from collections import Counter, defaultdict
from itertools import combinations
import json
import random
from time import perf_counter, process_time

import model
import replay
from run import CARRIERS, PANELS, P, RESULTS, SEED, carrier_rows, corpus, observation_edges, save, utc


def candidate_pairs(edges, stride, width):
    by_d = defaultdict(dict)
    for edge in edges:
        _, _, s, t = edge
        by_d[(t - s) % P].setdefault(s, edge)
    seen = {}
    for same_difference in by_d.values():
        for left, right in combinations(same_difference.values(), 2):
            distance = (stride * (left[2] - right[2])) % P
            if min(distance, P - distance) >= width:
                mask = model.mask_of([*left[2:], *right[2:]])
                seen.setdefault(mask, (mask, left, right))
    return list(seen.values())


def greedy(order):
    size = 0
    chosen = []
    for edge in order:
        if not (size & edge[0]):
            chosen.append(edge)
            size |= edge[0]
    return chosen


def improve(pool, packed):
    while True:
        used = 0
        for edge in packed:
            assert not (used & edge[0])
            used |= edge[0]
        for i, old in enumerate(packed):
            remainder = used ^ old[0]
            options = [e for e in pool if not (e[0] & remainder)]
            pair = next(((a, b) for a, b in combinations(options, 2) if not (a[0] & b[0])), None)
            if pair is not None:
                packed = [*packed[:i], *packed[i + 1:], *pair]
                break
        else:
            return packed


def packing(pool, rng):
    degree = Counter(g for mask, _, _ in pool for g in model.values(mask))
    order = sorted(pool, key=lambda e: (model.size(e[0]),
                                       sum(degree[g] for g in model.values(e[0])), e[0]))
    best = greedy(order)
    for _ in range(128):
        rng.shuffle(order)
        attempt = greedy(order)
        if len(attempt) > len(best):
            best = attempt
    return improve(pool, best)


def check(packed, physical, stride, width):
    visited = set()
    proof = []
    for mask, left, right in packed:
        u, v, s, t = *left[2:], *right[2:]
        symbols = {u, v, s, t}
        assert set(model.values(mask)) == symbols
        assert not visited & symbols
        visited |= symbols
        for a in (stride, P - stride):
            assert (a * (v - u)) % P == (a * (t - s)) % P
            first = {w for w in range(P) if (a * u + w) % P < width}
            second = {w for w in range(P) if (a * s + w) % P < width}
            assert len(first) == len(second) == width and not first & second
        proof.append([replay.physical_edge(physical, left, PANELS),
                      replay.physical_edge(physical, right, PANELS)])
    return proof


def controls():
    cases = json.loads((RESULTS / "plants.json").read_text())["positive_cases"]
    tests = 0
    for case in cases:
        for trim in range(2):
            assert not candidate_pairs(observation_edges(case["packet"], trim), 1, case["width"])
            tests += 1
    return tests


def main():
    start, wall, cpu = utc(), perf_counter(), process_time()
    count = controls()
    csv_rows = carrier_rows()
    messages = json.loads(CARRIERS[0].read_text())["messages"]
    physical = replay.read_eyes(messages, corpus.NAMES, csv_rows)
    packet = [[tri["value"] for tri in panel[1:]] for panel in physical]
    results = []
    for trim in range(2):
        edges = observation_edges(packet, trim)
        rows = []
        for stride in range(1, (P + 1) // 2):
            pool = candidate_pairs(edges, stride, 29)
            rng = random.Random(SEED + 6 + P * trim + stride)
            selected = packing(pool, rng)
            witness = check(selected, physical, stride, 29)
            rows.append({"stride_pair": [stride, P - stride], "candidate_glyph_sets": len(pool),
                         "bound": len(witness), "physical": witness})
        minimum = min(row["bound"] for row in rows)
        maximum = max(row["bound"] for row in rows)
        results.append({"trim": trim, "least_certified": minimum, "most_certified": maximum,
                        "charts": rows})
        print("trim", trim, "localized chart changes at least", minimum, "range", minimum, maximum)
    save("chart_faults.json", {"controls": count, "seed_base": SEED + 6, "width": 29,
                              "scopes": results, "start": start, "end": utc(),
                              "seconds": perf_counter() - wall,
                              "cpu_seconds": process_time() - cpu})


if __name__ == "__main__":
    main()
