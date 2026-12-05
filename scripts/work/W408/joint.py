"""Combine observed output and shifted-sum support, and audit full F83 ranks."""

from collections import Counter
from itertools import combinations, permutations
import json
from math import comb
import time

from core import RESULTS, chart, complete, star_decomposition
from run import restrictions, write


def affine_actions(q):
    for a in range(1, q - 1):
        inverse_a, inverse_sum = pow(a, -1, q), pow(a + 1, -1, q)
        for b in range(q):
            yield a, b, tuple((y - b) * inverse_a % q for y in range(q)), inverse_sum


def components(edges):
    paths, closed = [], []
    leftover = set(edges)
    for head in sorted(edges.keys() - set(edges.values())):
        path = [head]
        while path[-1] in edges:
            leftover.remove(path[-1])
            path.append(edges[path[-1]])
        paths.append(path)
    while leftover:
        head = leftover.pop()
        cycle = [head]
        while edges[cycle[-1]] != head:
            cycle.append(edges[cycle[-1]])
            leftover.remove(cycle[-1])
        closed.append(cycle)
    return paths, closed


def score_chart(q, pairs, config, best):
    a, b, inv, inverse_sum = config
    edges = {}
    support, fixed = set(), set()
    for x, y in pairs:
        h = inv[y]
        if h == x:
            fixed.add(x)
        else:
            edges[x] = h
            support.update((x, h, (x + y - b) * inverse_sum % q))
    if len(support) >= best > 0:
        return None
    if not support:
        return 0
    _, cycles = components(edges)
    moved = len(support)
    detached = moved - sum(map(len, cycles))
    if detached == 1:
        if moved + len(fixed) == q:
            return None
        moved += 1
    return moved + len(cycles) + bool(detached)


def optimize(q, pairs, affines):
    sums = {(x + y) % q for x, y in pairs}
    if len(sums) != len(pairs):
        return None, None
    best = 2 * q
    winner = None
    for config in affines:
        rank = score_chart(q, pairs, config, best)
        if rank is not None and rank < best:
            best, winner = rank, config
            if best == 0:
                break
    return (best, winner) if winner is not None else (None, None)


def verify_relaxed(q, pairs, rank, config):
    a, b, _, _ = config
    h = {x: (y - b) * pow(a, -1, q) % q for x, y in pairs}
    sums = {(x + y - b) * pow(a + 1, -1, q) % q for x, y in pairs if y != (a * x + b) % q}
    paths, cycles = components({x: y for x, y in h.items() if x != y})
    used = {x for comp in paths + cycles for x in comp}
    extra = sorted(sums - used)
    loop = [x for path in paths for x in path] + extra
    if len(loop) == 1:
        loop.append(next(x for x in range(q) if x not in used and x not in h and x not in loop))
    mapping = dict(enumerate(range(q + 1)))
    for cycle in cycles + [loop]:
        mapping.update(zip(cycle, cycle[1:] + cycle[:1]))
    assert all(mapping[x] == y for x, y in h.items())
    assert all(mapping[x] != x for x in sums)
    action = tuple(mapping.values())
    assert sorted(action) == list(range(q + 1))
    assert len(star_decomposition(q, action)) == rank
    return {"affine": [a, b], "residual": action,
            "is_complete": complete(q, tuple((a * mapping[x] + b) % q for x in range(q)))}


def actual_complete_affine_rank(q, perm, affines):
    return min(len(star_decomposition(q, tuple(inv[y] for y in perm) + (q,))) for a, b, inv, _ in affines)


def audit_small(q):
    started = time.monotonic()
    affines = list(affine_actions(q))
    best_complete = {}
    all_partials = set()
    for perm in permutations(range(q)):
        parts = list(restrictions(perm))
        all_partials.update(parts)
        if complete(q, perm):
            r = actual_complete_affine_rank(q, perm, affines)
            for pairs in parts:
                best_complete[pairs] = min(r, best_complete.get(pairs, 2 * q))
    summary = Counter()
    slack = Counter()
    failing_example = None
    assert len(affines) == q * (q - 2)
    for pairs in sorted(all_partials):
        rank, config = optimize(q, pairs, affines)
        truth = best_complete.get(pairs)
        if rank is None:
            assert truth is None
            summary["relaxation_infeasible"] += 1
        elif truth is None:
            verify_relaxed(q, pairs, rank, config)
            summary["optimistic_feasible_but_no_complete_extension"] += 1
            if failing_example is None:
                failing_example = {"arrows": pairs, "relaxed_rank": rank,
                                   "witness": verify_relaxed(q, pairs, rank, config)}
        else:
            assert rank <= truth
            slack[truth - rank] += 1
            verify_relaxed(q, pairs, rank, config)
            summary["complete_extension_exists"] += 1
    return {"q": q, "partial_injections": len(all_partials), "summary": summary,
            "gap_to_exact_admissible_affine_rank": slack, "optimistic_example": failing_example,
            "seconds": time.monotonic() - started}


def ratio_votes(q, perm):
    inverse = [0] + [pow(x, -1, q) for x in range(1, q)]
    votes = Counter()
    for i, j, k in combinations(range(q), 3):
        u, v, w = perm[i], perm[j], perm[k]
        num, den = (w - u) * (k - j), (w - v) * (k - i)
        matrix = ((den * u - num * v) % q, (num * v * i - den * u * j) % q,
                  (den - num) % q, (num * i - den * j) % q)
        scale = inverse[next(c for c in matrix if c)]
        votes[tuple(c * scale % q for c in matrix)] += 1
    return votes


def residual_from_matrix(q, perm, matrix):
    a, b, c, d = matrix
    fixed = (*perm, q)
    residual = [None] * (q + 1)
    for x, y in enumerate(fixed):
        num, den = (a, c) if x == q else ((a * x + b) % q, (c * x + d) % q)
        u = q if den == 0 else num * pow(den, -1, q) % q
        residual[u] = y
    assert sorted(residual) == list(range(q + 1))
    return residual


def rank_check_83(plants):
    q = 83
    out = []
    for row in plants["packets"]:
        perm = tuple(row["permutation"])
        supplied = row["scores"]["projective"]
        claimed = supplied["rank"]["value"]
        votes = ratio_votes(q, perm)
        threshold = q - claimed
        assert threshold >= 3
        maximum = next(k for k in range(3, q + 1) if comb(k, 3) == max(votes.values()))
        assert maximum == supplied["observed"]["value"]
        shortlist = [m for m, n in votes.items() if n >= comb(threshold, 3)]
        ranks = [len(star_decomposition(q, residual_from_matrix(q, perm, m))) for m in shortlist]
        assert min(ranks) == claimed and ranks.count(claimed) == supplied["rank"]["ties"]
        out.append({"id": row["id"], "rank": claimed, "threshold": threshold,
                    "interpolated_maps": len(votes), "rank_candidates": len(ranks)})
    return out


def audit_f83():
    started = time.monotonic()
    q = 83
    affines = list(affine_actions(q))
    plants = json.loads((RESULTS / "plants.json").read_text())
    exposure = json.loads((RESULTS / "exposure.json").read_text())
    assert len(affines) == 6723
    rank_replay = rank_check_83(plants)
    rows = {}
    for label, witness in exposure["witnesses"].items():
        pairs = witness["arrows"]
        rows[label] = {"prefix_relaxed_ranks": [], "thresholds": []}
        ranked = rows[label]["prefix_relaxed_ranks"]
        for d, scores in enumerate(witness["by_prefix"]):
            rank, config = optimize(q, pairs[:d], affines)
            assert rank is not None
            verify_relaxed(q, pairs[:d], rank, config)
            assert rank >= scores["affine"]["rank"]["value"]
            ceiling = scores["affine"]["complete_ceiling"]["value"]
            assert rank == 0 or rank >= q - ceiling + 1
            ranked.append(rank)
        for length, earlier in enumerate(witness["first_failures"][:21]):
            first = next((d for d, r in enumerate(ranked) if r > 2 * length), None)
            base = min(earlier["affine_rank"], earlier["affine_sum_ceiling"])
            assert first <= base
            rows[label]["thresholds"].append({"length": length, "combined_first_rejection": first,
                                              "earliest_separate_rejection": base,
                                              "gain_in_distinct_inputs": base - first})
    return {"relative_rank_replay": rank_replay, "exposure": rows, "seconds": time.monotonic() - started}


def main():
    started = time.monotonic()
    audit = {"small": [audit_small(q) for q in (5, 7)], "f83": audit_f83()}
    audit["seconds"] = time.monotonic() - started
    write("joint.json", audit)


if __name__ == "__main__":
    main()
