"""Rebuild arrows from CSV and check exclusions by static output supports."""

from collections import Counter
import csv
from itertools import combinations
import time

from common import ATLAS, CSV, LONG_NAMES, ORDER, read, total_cpu


def csv_atlas():
    bodies = {name: [] for name in LONG_NAMES}
    with CSV.open(newline="") as handle:
        for row in csv.DictReader(handle):
            seq = bodies[row["message"]]
            assert int(row["index"]) == len(seq)
            number = int(row["digits_base5"], 5)
            assert number == int(row["value"])
            seq.append(number)
    sequences = {short: bodies[long][1:] for short, long in zip(ORDER, LONG_NAMES)}
    assert sum(map(len, sequences.values())) == 1027
    result = {}
    for spec in read(ATLAS)["rows"]:
        origin, dest = spec["bodies"]
        (i, end_i), (j, end_j) = spec["coordinates"]
        assert end_i - i == end_j - j == spec["length"]
        placed = [(sequences[origin][i + k], sequences[dest][j + k]) for k in range(spec["length"])]
        arrows = sorted(set(placed))
        assert arrows == [tuple(edge) for edge in spec["forward_map"]]
        result[spec["id"]] = {"arrows": arrows, "aligned": placed}
    return result


def replay_product(q, perm, arrows, word, cap):
    """Evaluate every factor with an independently constructed inverse table."""
    expected = list(range(q))
    inverses = {0: 0}
    for v in range(1, q):
        inverses[v] = next(j for j in range(1, q) if j * v % q == 1)
    count = 0
    factors = word["factors"]
    for factor in factors:
        a, b = factor["affine"]
        assert 1 <= a < q
        expected = [(a * v + b) % q for v in expected]
        assert len(factor["inversion_centers"]) <= 2
        for center in factor["inversion_centers"]:
            count += 1
            expected = [(center + inverses[(v - center) % q]) % q for v in expected]
    assert count <= cap and count == word["rank_upper"]
    assert expected == list(perm)
    assert sorted(expected) == sorted((x + y) % q for x, y in enumerate(expected)) == list(range(q))
    assert all(expected[x] == y for x, y in arrows)
    return {"inversions": count, "factors": len(factors)}


def closed_lengths(edges):
    """Peel directed paths, leaving only closed components."""
    remaining = set(edges)
    image = set(edges.values())
    for head in remaining - image:
        while head in remaining:
            remaining.remove(head)
            head = edges[head]
    lengths = []
    while remaining:
        v = min(remaining)
        length = 0
        while v in remaining:
            remaining.remove(v)
            length += 1
            v = edges[v]
        lengths.append(length)
    return lengths


def affine_cost(q, perm):
    best = 2 * q
    for a in range(1, q - 1):
        for b in range(q):
            edges = {(a * x + b) % q: y for x, y in enumerate(perm) if (a * x + b) % q != y}
            best = min(best, len(edges) + len(closed_lengths(edges)))
    return best


def independent_agreement(q, arrows):
    """Interpolate slopes from pairs, separate from the intercept histogram."""
    if not arrows:
        return 0
    labels = set(arrows)
    best = 1
    seen = set()
    for (x, y), (v, w) in combinations(arrows, 2):
        a = (w - y) * pow((v - x) % q, -1, q) % q
        b = (y - a * x) % q
        if a == q - 1 or (a, b) in seen:
            continue
        seen.add((a, b))
        size = sum((x0, (a * x0 + b) % q) in labels for x0, _ in arrows)
        best = max(best, size)
    return best


def cover(q, arrows, cap, deadline=float("inf"), support_limit=150_000, node_limit=2_000_000):
    """Enumerate sets in output coordinates and assign actual images.

    The triples are (u,y,(u+a*y)/(1+a)) for u=A(x), with both
    permutations required to cover the same fixed set of moved vertices.
    """
    start = time.process_time()
    sums = {}
    for x, y in arrows:
        sums.setdefault((x + y) % q, []).append((x, y))
    for s, edges in sums.items():
        if len(edges) > 1:
            return {"status": "UNSAT", "sum_collision": [s, edges[:2]],
                    "cpu_seconds": time.process_time() - start}

    field = set(range(q))
    nodes = supports = 0
    stages = {"agreement": 0, "support": 0, "cycle": 0}
    by_size = Counter()
    cost_counts = Counter()

    def receipt(status, **extra):
        return {"status": status, "charts": stages, "support_sets": supports,
                "support_sizes": by_size, "nodes": nodes, "leaf_costs": cost_counts,
                "cpu_seconds": time.process_time() - start, **extra}

    class CapReached(Exception):
        pass

    def assign(normalized, arcs, extent, free_inputs, free_images, free_sums):
        nonlocal nodes
        if nodes == node_limit or (nodes % 256 == 0 and total_cpu() >= deadline):
            raise CapReached
        nodes += 1
        if not free_inputs:
            cost = len(extent) + len(closed_lengths(arcs))
            cost_counts[cost] += 1
            return arcs.copy() if cost <= cap else None
        menus = [
            ([(y, normalized[u][y]) for y in sorted(free_images - {u})
              if normalized[u][y] in free_sums], u)
            for u in sorted(free_inputs)
        ]
        options, u = min(menus, key=lambda row: len(row[0]))
        for y, site in options:
            arcs[u] = y
            result = assign(normalized, arcs, extent, free_inputs - {u},
                            free_images - {y}, free_sums - {site})
            del arcs[u]
            if result is not None:
                return result
        return None

    try:
        for a in range(1, q - 1):
            if total_cpu() >= deadline:
                raise CapReached
            inv = pow(a + 1, -1, q)
            normalized = tuple(tuple((u + a * y) * inv % q for y in range(q)) for u in range(q))
            for b in range(q):
                mapped = {((a * x + b) % q): y for x, y in arrows}
                arcs = {u: y for u, y in mapped.items() if u != y}
                if len(arcs) > max(0, cap - 1):
                    continue
                stages["agreement"] += 1
                sum_sites = {normalized[u][y] for u, y in arcs.items()}
                fixed = mapped.keys() - arcs.keys()
                compulsory = arcs.keys() | set(arcs.values()) | sum_sites
                if len(compulsory) > max(0, cap - 1) or compulsory & fixed:
                    continue
                stages["support"] += 1
                cycles = closed_lengths(arcs)
                base = len(compulsory) + len(cycles) + (len(compulsory) > sum(cycles))
                if base > cap:
                    continue
                stages["cycle"] += 1
                optional = sorted(field - compulsory - fixed)
                for n in range(min(len(optional), cap - len(compulsory)) + 1):
                    size = len(compulsory) + n
                    if size + len(cycles) + (size > sum(cycles)) > cap:
                        break
                    for extra in combinations(optional, n):
                        if supports == support_limit:
                            raise CapReached
                        extent = compulsory | set(extra)
                        supports += 1
                        by_size[size] += 1
                        result = assign(normalized, arcs, extent, extent - arcs.keys(),
                                        extent - set(arcs.values()), extent - sum_sites)
                        if result is not None:
                            xs = [(a * x + b) % q for x in range(q)]
                            return receipt("SAT", affine=[a, b], support=sorted(extent),
                                           permutation=[result.get(u, u) for u in xs])
    except CapReached:
        return receipt("UNKNOWN")
    return receipt("UNSAT")
