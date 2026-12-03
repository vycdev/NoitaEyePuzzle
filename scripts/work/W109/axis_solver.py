"""Cyclic-isotope completion with one literal coordinate axis supplied."""

from collections import Counter
from itertools import combinations
from time import process_time

from cyclic_solver import Budget, SearchLimit, extend_chart, place_components, replay_chart
from linear import add_scaled, echelon, reduce_coefficients


AXES = ("row", "letter", "output")


def edge(cell, axis, supplied, p):
    x, b, y = cell
    if axis == "row":
        return b, p + y, supplied[x]
    if axis == "letter":
        return x, p + y, supplied[b]
    return b, p + x, supplied[y]


def graph_find(edges, p):
    adjacency = {}
    for i, (u, v, k) in enumerate(edges):
        adjacency.setdefault(u, []).append((v, k, i, 1))
        adjacency.setdefault(v, []).append((u, -k, i, -1))
    potential, paths, groups = {}, {}, []
    for root in sorted(adjacency):
        if root in potential:
            continue
        potential[root], paths[root] = 0, {}
        pending = [root]
        members = [root]
        for u in pending:
            for v, delta, index, sign in adjacency[u]:
                target = (potential[u] + delta) % p
                if v not in potential:
                    potential[v] = target
                    paths[v] = dict(paths[u])
                    add_scaled(paths[v], {index: sign}, 1, p)
                    pending.append(v)
                    members.append(v)
                elif potential[v] != target:
                    path = dict(paths[u])
                    add_scaled(path, paths[v], -1, p)
                    add_scaled(path, {index: sign}, 1, p)
                    return None, {"kind": "cycle", "weights": sorted(path.items()), "pair": None}
        seen = {}
        for v in members:
            key = (v < p, potential[v])
            earlier = seen.setdefault(key, v)
            if earlier != v:
                path = dict(paths[earlier])
                add_scaled(path, paths[v], -1, p)
                return None, {"kind": "collision", "weights": sorted(path.items()), "pair": (earlier, v)}
        groups.append(tuple(members))
    return (potential, groups), None


def elimination_rejects(edges, p):
    constant = 2 * p
    equations = [{u: p - 1, v: 1, constant: -k % p} if k else {u: p - 1, v: 1} for u, v, k in edges]
    basis, _ = echelon(equations, p)
    if constant in basis:
        return True
    signatures = set()
    for v in sorted({i for u, w, _ in edges for i in (u, w)}):
        form = tuple(sorted(reduce_coefficients({v: 1}, basis, p).items()))
        key = (v < p, form)
        if key in signatures:
            return True
        signatures.add(key)
    return False


def verify_weight(edges, certificate, p):
    total = Counter()
    rhs = 0
    for index, coefficient in certificate["weights"]:
        u, v, k = edges[index]
        total[u] -= coefficient
        total[v] += coefficient
        rhs += k * coefficient
    lhs = {v: w % p for v, w in total.items() if w % p}
    if certificate["kind"] == "cycle":
        assert not lhs and rhs % p
    else:
        first, second = certificate["pair"]
        assert first != second and (first < p) == (second < p)
        assert lhs == {first: 1, second: p - 1} and rhs % p == 0


def unpack(potential, groups, offsets, axis, supplied, p):
    first, second = {}, {}
    for i, group in enumerate(groups):
        for v in group:
            val = (potential[v] + offsets[i]) % p
            if v < p:
                first[v] = -val % p if axis == "output" else val
            else:
                second[v - p] = val
    a, b = extend_chart(first, p), extend_chart(second, p)
    if axis == "row":
        return {"row": supplied, "letter": a, "output": b}
    if axis == "letter":
        return {"row": a, "letter": supplied, "output": b}
    return {"row": b, "letter": a, "output": supplied}


def solve_one_axis(cells, axis, supplied, p, deadline, nodes=20_000):
    edges = [edge(cell, axis, supplied, p) for cell in cells]
    reduced, certificate = graph_find(edges, p)
    assert bool(certificate) == elimination_rejects(edges, p)
    if certificate:
        verify_weight(edges, certificate, p)
        return {"status": "UNSAT", "certificate": certificate}
    potential, groups = reduced
    patterns = [
        tuple(sum(1 << potential[v] for v in group if (v < p) == side) for side in (True, False))
        for group in groups
    ]
    primary = Budget(nodes, min(deadline, process_time() + 2))
    try:
        witness = place_components(patterns, groups, p, False, primary)
    except SearchLimit:
        return {"status": "UNKNOWN", "nodes": primary.offset_nodes}
    if witness is not None:
        chart = unpack(potential, groups, witness, axis, supplied, p)
        replay_chart(cells, chart, p)
        return {"status": "SAT", "chart": chart, "nodes": primary.offset_nodes}
    reverse = Budget(nodes, min(deadline, process_time() + 2))
    try:
        confirm = place_components(patterns, groups, p, True, reverse)
    except SearchLimit:
        return {"status": "UNKNOWN", "forward_exhausted": True, "nodes": primary.offset_nodes}
    assert confirm is None
    return {"status": "UNSAT", "reason": "two_pack_exhaustions",
            "nodes": primary.offset_nodes, "reverse_nodes": reverse.offset_nodes}


def affine_with_unknown_letters(rows, p):
    letters_seen = {}
    anchor = None
    for i, (s, b, t) in enumerate(rows):
        j, x, y = letters_seen.setdefault(b, (i, s, t))
        if x != s:
            anchor = (j, i)
            fixed_slope = (t - y) * pow((s - x) % p, -1, p) % p
            break
    slopes = range(2, p) if anchor is None else (fixed_slope,)
    blockers, passes = {}, []
    if anchor is not None and fixed_slope not in range(2, p):
        blockers[fixed_slope] = anchor
        slopes = ()
    for slope in slopes:
        by_letter, by_intercept = {}, {}
        for i, (s, b, t) in enumerate(rows):
            intercept = (t - slope * s) % p
            val, j = by_letter.setdefault(b, (intercept, i))
            name, k = by_intercept.setdefault(intercept, (b, i))
            if val != intercept or name != b:
                pair = (j if val != intercept else k, i)
                blockers[slope] = tuple(sorted(set(pair + (anchor or ()))))
                break
        else:
            passed = (slope, {b: intercept * pow((1 - slope) % p, -1, p) % p
                              for b, (intercept, _) in by_letter.items()})
            passes.append(passed)

    def brute(cells):
        return [
            a for a in range(2, p)
            if len({(b, (t - a * s) % p) for s, b, t in cells})
            == len({b for _, b, _ in cells})
            == len({(t - a * s) % p for s, _, t in cells})
        ]

    assert [slope for slope, _ in passes] == brute(rows)
    if passes:
        slope, ranks = passes[0]
        theta = [(1 - slope) * d % p for d in range(p)]
        assert len(set(theta)) == len({(y - d) % p for d, y in enumerate(theta)}) == p
        assert all(t == (s + theta[(ranks[b] - s) % p]) % p for s, b, t in rows)
        return {"status": "SAT", "slope": slope, "letter_ranks": ranks, "slopes_surviving": len(passes)}
    witness = sorted(set(i for group in blockers.values() for i in group))
    assert witness and not brute([rows[i] for i in witness])
    assert anchor is None or len(witness) <= 4
    return {"status": "UNSAT", "witness": witness, "repeat_anchor": anchor}
