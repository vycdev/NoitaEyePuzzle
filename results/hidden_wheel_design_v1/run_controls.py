#!/usr/bin/env python3
"""Synthetic-only controls for a motif-free additive-walk graph constraint."""
from __future__ import annotations

import hashlib
import itertools
import json
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = 83
Q = frozenset({0, *range(33, 59)})
P = frozenset(range(33, 59))


def arc_consistency(n: int, m: int, q: frozenset[int], edges: tuple[tuple[int, int], ...]):
    """Return (consistent, domains); only a sound necessary filter."""
    domains = [set(range(m)) for _ in range(n)]
    if n:
        domains[0] = {0}  # free global translation
    constraints = list(edges)
    for u, v in edges:
        if u == v:
            constraints.append((u, v))
    changed = True
    while changed:
        changed = False
        for u, v in constraints:
            du, dv = domains[u], domains[v]
            keep_u = {a for a in du if any((b-a) % m in q for b in dv)}
            if not keep_u:
                return False, domains
            if keep_u != du:
                domains[u] = keep_u
                du = keep_u
                changed = True
            keep_v = {b for b in dv if any((b-a) % m in q for a in du)}
            if not keep_v:
                return False, domains
            if keep_v != dv:
                domains[v] = keep_v
                changed = True
    return True, domains


def exact_exists(n: int, m: int, q: frozenset[int], edges: tuple[tuple[int, int], ...]) -> bool:
    for vals in itertools.permutations(range(m), n):
        if n and vals[0] != 0:
            continue
        if all((vals[v]-vals[u]) % m in q for u, v in edges):
            return True
    return False


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    started = time.monotonic()
    # Exhaust every directed graph, including loops, for n<=3 and m=4.
    tiny_cases = 0
    feasible_cases = 0
    false_rejects = 0
    false_accepts = 0
    tiny_q = frozenset({0, 1})
    for n in range(1, 4):
        arcs = tuple(itertools.product(range(n), repeat=2))
        for mask in range(1 << len(arcs)):
            edges = tuple(e for bit, e in enumerate(arcs) if mask >> bit & 1)
            exact = exact_exists(n, 4, tiny_q, edges)
            ac_ok, _ = arc_consistency(n, 4, tiny_q, edges)
            tiny_cases += 1
            feasible_cases += int(exact)
            false_rejects += int(exact and not ac_ok)
            false_accepts += int(ac_ok and not exact)

    # Fixed-Q 83 positive: one static bijection and several arbitrary body starts.
    # Coordinates are a fixed permutation; each edge is drawn from the declared Q.
    coords = tuple((17*i + 9) % M for i in range(M))  # 17 is a unit modulo 83.
    inv = {x: i for i, x in enumerate(coords)}
    body_starts = (0, 11, 37, 70)
    positive_edges = []
    positive_bodies = []
    for body_index, start in enumerate(body_starts):
        path = [((start + j * (body_index + 3)) % M) for j in range(9)]
        steps = [33 + ((body_index * 5 + j * 7) % 26) for j in range(len(path)-1)]
        # Encode a path in coordinate order by selecting labels whose coordinates
        # follow the selected additive steps; each body has an independent start.
        walk = [coords[path[0]]]
        for step in steps:
            walk.append((walk[-1] + step) % M)
        labels = [inv[x] for x in walk]
        edges = tuple(zip(labels, labels[1:]))
        positive_bodies.append(edges)
        positive_edges.extend(edges)
    positive_edges = tuple(positive_edges)
    positive_ok, positive_domains = arc_consistency(M, M, Q, positive_edges)
    # Directly verify the planted full bijection and every edge.
    planted_ok = len(set(coords)) == M and all((coords[v]-coords[u]) % M in Q for u, v in positive_edges)

    # Local obstruction: u<->v and two distinct vertices each forming u->v->w->u.
    # Each triangle forces first step 50 and both remaining steps 58, hence both
    # w's would occupy the same coordinate. Verify all possible steps explicitly.
    triangle_step_sums = sorted({a+b+c for a, b, c in itertools.product(P, repeat=3) if (a+b+c) % M == 0})
    mutual_d = sorted(d for d in range(1, M) if d in P and (-d) % M in P)
    forward_triangle_d = sorted(d for d in mutual_d if any((d+b+c) % M == 0 for b in P for c in P))
    reverse_triangle_d = sorted(d for d in mutual_d if any(((-d)+b+c) % M == 0 for b in P for c in P))
    two_triangle_certificate = {
        "mutual_differences": mutual_d,
        "forward_triangle_compatible_differences": forward_triangle_d,
        "reverse_triangle_compatible_differences": reverse_triangle_d,
        "directed_triangle_step_sums": triangle_step_sums,
        "conclusion": "at most one distinct common w per permitted orientation; both orientations cannot occur",
    }

    # Difference-set autocorrelation for common out-neighbor bound.
    p_ac = {str(d): len(P.intersection({(x+d) % M for x in P})) for d in range(1, M)}
    q_ac = {str(d): len(Q.intersection({(x+d) % M for x in Q})) for d in range(1, M)}

    result = {
        "status": "PASS" if false_rejects == 0 and planted_ok and positive_ok else "FAIL",
        "scope": "synthetic controls only; no actual record/input/time sets read",
        "fixed_model": {"modulus": M, "Q": sorted(Q), "unequal_edge_subset": sorted(P)},
        "tiny_exhaustive": {"modulus": 4, "Q": sorted(tiny_q), "vertices_1_to_3": True,
                            "directed_graphs_including_loops": tiny_cases,
                            "exact_feasible_graphs": feasible_cases,
                            "arc_consistency_false_rejections": false_rejects,
                            "surviving_but_exactly_infeasible": false_accepts},
        "fixed_Q_positive": {"bodies_with_independent_starts": len(body_starts),
                             "edges": len(positive_edges), "planted_bijection_valid": planted_ok,
                             "arc_consistency_survives": positive_ok,
                             "full_exact_search_attempted": False,
                             "arc_domains_min_size": min(map(len, positive_domains))},
        "triangle_obstruction": two_triangle_certificate,
        "pair_intersection_max": {"P_33_58": max(map(int, p_ac.values())),
                                   "Q_including_zero": max(map(int, q_ac.values()))},
        "elapsed_seconds": round(time.monotonic()-started, 6),
        "source_sha256": sha256(Path(__file__)),
    }
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    if result["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
