"""Eliminate unknown panel-phase shifts without assigning them."""

import time
from collections import defaultdict

from periodic_copies import (
    add_scaled, arrow, atlas_scopes, collect_equal_signatures,
    plant, residue, reverse_dense_signatures, sparse_basis, swap_arrows,
)
from routes import N
from screen import ATLAS, NOTE, NAMES_SHORT, RESULTS, SEED, pin, read_atlas, read_eyes, write_json

PHASE_COLUMNS = 16 * len(NAMES_SHORT)


def sites(pair):
    a, i, b, j = pair
    return 16 * NAMES_SHORT.index(a) + i % 16, 16 * NAMES_SHORT.index(b) + j % 16


def pair_offsets(pairs, free_drift):
    panel_pairs = sorted({(a, b) for a, _, b, _ in pairs}) if free_drift else []
    return {pair: PHASE_COLUMNS + i for i, pair in enumerate(panel_pairs)}


def edge_equation(raw, pair, offsets, glyph_base, phases):
    a, _, b, _ = pair
    left, right = arrow(raw, pair)
    row = defaultdict(int)
    row[glyph_base + right] += 1
    row[glyph_base + left] -= 1
    if (a, b) in offsets:
        row[offsets[a, b]] -= 1
    if phases:
        u, v = sites(pair)
        row[u] += 1
        row[v] -= 1
    return {k: v % N for k, v in row.items() if v}


def path_edges(tree, start, end):
    parents = {start: None}
    frontier = [start]
    while frontier and end not in parents:
        node = frontier.pop()
        for other, edge, sign in tree[node]:
            if other not in parents:
                parents[other] = node, edge, sign
                frontier.append(other)
    if end not in parents:
        return None
    path = []
    node = end
    while node != start:
        node, edge, sign = parents[node]
        path.append((edge, sign))
    return path


def forest_equations(raw, pairs, offsets, glyph_base):
    tree = defaultdict(list)
    cycles = []
    for pair in reversed(pairs):
        u, v = sites(pair)
        expression = edge_equation(raw, pair, offsets, glyph_base, phases=False)
        path = path_edges(tree, u, v)
        if path is None:
            tree[u].append((v, expression, 1))
            tree[v].append((u, expression, -1))
        else:
            for edge, sign in path:
                add_scaled(expression, edge, -sign)
            cycles.append(expression)
    return cycles


def project_dense(equations, drift_count):
    """Project the independent graph cycles onto glyph columns."""
    matrix = [
        [row.get(k + PHASE_COLUMNS, 0) for k in range(drift_count + N)]
        for row in equations
    ]
    rank = 0
    for col in reversed(range(drift_count)):
        pivot_at = next((i for i in range(rank, len(matrix)) if matrix[i][col]), None)
        if pivot_at is None:
            continue
        matrix[rank], matrix[pivot_at] = matrix[pivot_at], matrix[rank]
        inverse = pow(matrix[rank][col], -1, N)
        pivot = [value * inverse % N for value in matrix[rank]]
        for i in range(rank + 1, len(matrix)):
            row = matrix[i]
            coef = row[col]
            if coef:
                matrix[i] = [(a - coef * b) % N for a, b in zip(row, pivot)]
        rank += 1
    assert all(not any(row[:drift_count]) for row in matrix[rank:])
    glyph_rows = [
        {g: value for g, value in enumerate(row[drift_count:]) if value}
        for row in matrix[rank:]
    ]
    return reverse_dense_signatures(glyph_rows)


def replay_physical(raw, pairs, combo, forced, free_drift):
    coefficients = {"glyph": defaultdict(int), "phase": defaultdict(int), "drift": defaultdict(int)}
    terms = []
    for i, weight in sorted(combo.items()):
        a, position_a, b, position_b = pairs[i]
        left, right = raw[a][1 + position_a], raw[b][1 + position_b]
        coefficients["glyph"][left] -= weight
        coefficients["glyph"][right] += weight
        coefficients["phase"][(a, position_a % 16)] += weight
        coefficients["phase"][(b, position_b % 16)] -= weight
        if free_drift:
            coefficients["drift"][(a, b)] -= weight
        terms.append({"weight": weight, "pair": pairs[i], "glyphs": [left, right]})
    assert all(value % N == 0 for groups in ("phase", "drift") for value in coefficients[groups].values())
    u, v = forced
    assert all(coefficients["glyph"][g] % N == (int(g == u) - int(g == v)) % N for g in range(N))
    return terms


def project(raw, pair_set, free_drift, independent=True):
    pairs = sorted(pair_set)
    for a, i, b, j in pairs:
        assert i < (len(raw[a]) - 1) // 16 * 16 and j < (len(raw[b]) - 1) // 16 * 16
    offsets = pair_offsets(pairs, free_drift)
    glyph_base = PHASE_COLUMNS + len(offsets)
    equations = [edge_equation(raw, pair, offsets, glyph_base, phases=True) for pair in pairs]
    basis = [(col, row) for col, row in sparse_basis(equations) if col >= glyph_base]
    collisions = collect_equal_signatures([
        residue({glyph_base + g: 1}, basis)[0] for g in range(N)
    ])
    if independent:
        cycles = forest_equations(raw, pairs, offsets, glyph_base)
        assert project_dense(cycles, len(offsets)) == (len(basis), collisions)
    certificate = None
    if collisions:
        u, v = collisions[0][:2]
        remainder, combo = residue({glyph_base + u: 1, glyph_base + v: N - 1}, basis)
        assert not remainder and combo
        certificate = {
            "glyph_pair": [u, v], "terms": replay_physical(raw, pairs, combo, (u, v), free_drift),
        }
    return {
        "pair_count": len(pairs), "rank": len(basis), "forced_groups": collisions,
        "forced_pair_count": sum(len(g) * (len(g) - 1) // 2 for g in collisions),
        "certificate": certificate,
    }


def drift_controls():
    a, b, c = NAMES_SHORT[:3]
    pairs = {(a, 0, b, 0), (b, 16, c, 0), (a, 16, c, 16)}
    for case in range(16):
        levels = [2 * case + x for x in range(4)]
        u, v, w, z = levels
        out = {panel: [124] + [82] * 32 for panel in (a, b, c)}
        out[a][1], out[b][1] = u, v
        out[b][17], out[c][1] = w, w
        out[a][17], out[c][17] = z, z
        drift = {(a, b): 1, (b, c): 0, (a, c): 0}
        for left, i, right, j in pairs:
            assert (out[right][j + 1] - out[left][i + 1]) % N == drift[left, right]
        assert project(out, pairs, True)["forced_pair_count"] == 0
        assert project(out, pairs, False)["forced_groups"] == [[u, v]]
    return {"positive_with_drift": 16, "negative_without_drift": 16}


def main():
    start = time.perf_counter()
    assert "## Follow-up 4 as fixed before running" in NOTE.read_text(encoding="utf-8")
    control_counts = drift_controls()
    scopes = atlas_scopes(read_atlas())
    eyes = read_eyes()
    lengths = {panel: len(row) for panel, row in eyes.items()}
    for case in range(16):
        for arm in (0, 1):
            raw = plant(lengths, scopes["all"], SEED + 1600 + 10 * case + arm, arm == 1)
            for scope in ("P01–P05", "P06–P18", "all"):
                assert not any(project(raw, scopes[scope], free)["forced_pair_count"] for free in (False, True))
            if arm == 1:
                p = min(scopes["P01"])
                a, i, b, j = p
                q = (a, i + 16, b, j + 16)
                raw = swap_arrows(raw, p, q)
                assert all(project(raw, scopes["P01"], free)["forced_pair_count"] for free in (False, True))
        if time.perf_counter() - start > 300:
            raise TimeoutError("Fixed 300-second projection cap")
    observed = {}
    for scope, pairs in scopes.items():
        observed[scope] = {
            "literal": project(eyes, pairs, False),
            "panel_pair_drift": project(eyes, pairs, True),
        }
        a, b = observed[scope].values()
        assert a["forced_pair_count"] >= b["forced_pair_count"]
        print(scope, (a["rank"], a["forced_pair_count"]), (b["rank"], b["forced_pair_count"]))
    receipt = {
        "command": "python3 -B scripts/work/W182/phase_cycles.py",
        "inputs": [pin(ATLAS)], "drift_controls": control_counts,
        "positive_packets": 32, "swapped_controls": 16, "scopes": observed,
        "elapsed_seconds": time.perf_counter() - start,
    }
    write_json(RESULTS / "phase_cycles.json", receipt)
    print(f"{receipt['elapsed_seconds']:.3f} seconds")


if __name__ == "__main__":
    main()
