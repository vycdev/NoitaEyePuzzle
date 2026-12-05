"""Exhaust F3 and F5 using permutation banks as the reference oracle."""

from collections import Counter
from itertools import combinations_with_replacement, permutations
from math import factorial
from time import process_time

import bank
import replay


def subset_images(weights):
    images = [0]
    for bit in weights:
        images.extend([image | bit for image in images])
    return images


def pack(rows, n):
    return sum(mask << (u * n) for u, mask in enumerate(rows))


def complete_unions(n, loopless):
    candidates = [pack([1 << v for v in move], n)
                  for move in permutations(range(n))
                  if not loopless or all(u != v for u, v in enumerate(move))]
    unions = [set() for _ in range(n - int(loopless) + 1)]
    orders = [0] * len(unions)

    def visit(first, used, size):
        unions[size].add(used)
        orders[size] += 1
        for i in range(first, len(candidates)):
            move = candidates[i]
            if not used & move:
                visit(i + 1, used | move, size + 1)

    visit(0, 0, 0)
    return unions, orders


def full_orbits(n):
    # Sorting the packed rows quotients out left permutations. A remaining
    # orbit is exactly the set of sorted row lists obtained by permuting columns.
    column_maps = [subset_images([1 << v for v in p]) for p in permutations(range(n))]
    seen = bytearray(1 << (n * n))
    for rows in combinations_with_replacement(range(1 << n), n):
        representative = pack(rows, n)
        if seen[representative]:
            continue
        orbit = {pack(sorted(rotate[mask] for mask in rows), n) for rotate in column_maps}
        row_symmetry = 1
        for count in Counter(rows).values():
            row_symmetry *= factorial(count)
        for signature in orbit:
            assert not seen[signature]
            seen[signature] = 1
        yield representative, len(orbit) * (factorial(n) // row_symmetry)


def loopless_orbits(n):
    # Simultaneous relabelling keeps exactly the named diagonals forbidden.
    edges = [(u, v) for u in range(n) for v in range(n) if u != v]
    index = {edge: i for i, edge in enumerate(edges)}
    split = len(edges) // 2
    mask = (1 << split) - 1
    images = []
    for p in permutations(range(n)):
        weights = [1 << index[p[u], p[v]] for u, v in edges]
        images.append((subset_images(weights[:split]), subset_images(weights[split:])))
    decode = subset_images([1 << (u * n + v) for u, v in edges])
    seen = bytearray(1 << len(edges))
    for compact, representative in enumerate(decode):
        if seen[compact]:
            continue
        lo, hi = compact & mask, compact >> split
        orbit = {l[lo] | r[hi] for l, r in images}
        for signature in orbit:
            assert not seen[signature]
            seen[signature] = 1
        yield representative, len(orbit)


def exercise(n, loopless, deadline):
    allowed = bank.allowed_rows(n, loopless)
    unions, bank_counts = complete_unions(n, loopless)
    cases = loopless_orbits(n) if loopless else full_orbits(n)
    histogram = Counter()
    gaps = Counter()
    smallest_cut_graph = {}
    vertices_checked = trials = factor_checks = cuts = labeled = 0
    for observed_mask, multiplicity in cases:
        if process_time() > deadline:
            raise TimeoutError("small oracle exceeded its CPU cap")
        observed = [{v for v in range(n) if observed_mask >> (u * n + v) & 1}
                    for u in range(n)]
        edges = {(u, v) for u, row in enumerate(observed) for v in row}
        expected = [any(observed_mask & union == observed_mask for union in accepted)
                    for accepted in unions]
        minimum = expected.index(True)
        assert expected[minimum:] == [True] * (len(expected) - minimum)
        floor = max(*bank.degree_vectors(observed)[0], *bank.degree_vectors(observed)[1])
        for k, compatible in enumerate(expected):
            completed, failure = bank.complete(observed, allowed, k)
            assert (completed is not None) == compatible
            assert replay.feasible(n, loopless, edges, k) == compatible
            trials += 1
            if compatible:
                if k == minimum:
                    moves = bank.decompose(completed)
                    replay.check_bank(n, loopless, moves, edges, k)
                    factor_checks += 1
            elif k == minimum - 1 or failure["kind"] == "cut":
                terms = replay.check_exclusion(n, loopless, edges, failure)
                if failure["kind"] == "cut":
                    cuts += 1
                    prior = smallest_cut_graph.get(k)
                    if prior is None or len(edges) < prior["edges"]:
                        smallest_cut_graph[k] = {"edges": len(edges), "mask": observed_mask,
                                                 "cut": {**failure, **terms}}
        histogram[minimum] += multiplicity
        gaps[minimum - floor] += multiplicity
        labeled += multiplicity
        vertices_checked += 1
    assert labeled == 2 ** (n * (n - int(loopless)))
    return {"n": n, "loopless": loopless, "permutation_banks_by_k": bank_counts,
            "regular_unions_by_k": [len(level) for level in unions],
            "graph_orbits": vertices_checked, "labeled_graphs_covered": labeled,
            "tried_degrees": trials, "minimum_bank_checks": factor_checks,
            "capacity_cut_checks": cuts, "labeled_minimum_histogram": dict(histogram),
            "labeled_excess_over_degree_histogram": dict(gaps),
            "smallest_cut_graph_by_k": smallest_cut_graph}


def run(cap_seconds):
    start = process_time()
    cases = [exercise(n, loopless, start + cap_seconds)
             for n in (3, 5) for loopless in (False, True)]
    return {"cases": cases, "process_seconds": process_time() - start}
