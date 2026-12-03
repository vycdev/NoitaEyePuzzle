"""Certify rank collisions using only canceled 16-cell mask terms."""

import random
import time
from collections import defaultdict
from itertools import combinations

from routes import N
from screen import ATLAS, CSV, MESSAGES, NOTE, PREFIX, RESULTS, SEED, pin, read_atlas, read_eyes, write_json


def atlas_scopes(atlas):
    rows = {
        passage: {(a, i, b, j) for i, j in zip(p, q)}
        for passage, a, p, b, q in atlas
    }
    panel_groups = defaultdict(set)
    for passage, a, _, b, _ in atlas:
        panel_groups[f"{a}/{b}"].update(rows[passage])
    groups = {
        "P01–P05": set.union(*(rows[f"P{i:02d}"] for i in range(1, 6))),
        "P06–P18": set.union(*(rows[f"P{i:02d}"] for i in range(6, 19))),
        "all": set.union(*rows.values()),
    }
    return {**rows, **panel_groups, **groups}


def phase(pair):
    a, i, b, j = pair
    return a, i % 16, b, j % 16


def arrow(raw, pair):
    a, i, b, j = pair
    return raw[a][1 + i], raw[b][1 + j]


def difference(raw, pair):
    a, b = arrow(raw, pair)
    return (b - a) % N


def relation(raw, base, current):
    a, b = arrow(raw, base)
    c, d = arrow(raw, current)
    terms = defaultdict(int)
    for glyph, coefficient in ((d, 1), (c, -1), (b, -1), (a, 1)):
        terms[glyph] += coefficient
    return {glyph: coefficient % N for glyph, coefficient in terms.items() if coefficient % N}


def add_scaled(row, other, factor):
    for col, value in other.items():
        coefficient = (row.get(col, 0) + factor * value) % N
        if coefficient:
            row[col] = coefficient
        else:
            row.pop(col, None)


def sparse_basis(relations):
    pivots = {}
    for index, equation in enumerate(relations):
        row, provenance = equation.copy(), {index: 1}
        while row:
            col = min(row)
            if col not in pivots:
                inverse = pow(row[col], -1, N)
                pivots[col] = ({k: v * inverse % N for k, v in row.items()},
                               {k: v * inverse % N for k, v in provenance.items()})
                break
            basis_row, basis_provenance = pivots[col]
            scale = -row[col]
            add_scaled(row, basis_row, scale)
            add_scaled(provenance, basis_provenance, scale)
    return sorted(pivots.items())


def residue(vector, basis):
    eliminated = {}
    for col, (row, provenance) in basis:
        coefficient = vector.get(col, 0)
        if coefficient:
            add_scaled(vector, row, -coefficient)
            add_scaled(eliminated, provenance, coefficient)
    return tuple(sorted(vector.items())), eliminated


def collect_equal_signatures(signatures):
    groups = defaultdict(list)
    for glyph, signature in enumerate(signatures):
        groups[signature].append(glyph)
    return sorted(group for group in groups.values() if len(group) > 1)


def reverse_dense_signatures(relations):
    """Independent Gauss–Jordan elimination with descending pivots."""
    matrix = [[equation.get(g, 0) for g in range(N)] for equation in reversed(relations) if equation]
    pivot_rows = {}
    for glyph in reversed(range(N)):
        rank = len(pivot_rows)
        other = next((i for i in range(rank, len(matrix)) if matrix[i][glyph]), None)
        if other is None:
            continue
        matrix[rank], matrix[other] = matrix[other], matrix[rank]
        inverse = pow(matrix[rank][glyph], -1, N)
        pivot = [coefficient * inverse % N for coefficient in matrix[rank]]
        matrix[rank] = pivot
        for i, row in enumerate(matrix):
            if i != rank and row[glyph]:
                factor = row[glyph]
                matrix[i] = [(x - factor * y) % N for x, y in zip(row, pivot)]
        pivot_rows[glyph] = rank
    free = sorted(set(range(N)) - set(pivot_rows))
    signatures = [
        tuple((-matrix[pivot_rows[g]][f]) % N for f in free) if g in pivot_rows
        else tuple(int(f == g) for f in free)
        for g in range(N)
    ]
    return len(pivot_rows), collect_equal_signatures(signatures)


def replay_certificate(raw, pair_equations, combo, u, v):
    glyph_balance = [0] * N
    phase_balance = defaultdict(int)
    public = []
    for index, weight in sorted(combo.items()):
        base, current = pair_equations[index]
        assert phase(base) == phase(current)
        glyph_pairs = [arrow(raw, base), arrow(raw, current)]
        for left, right, direction in ((base, glyph_pairs[0], -1), (current, glyph_pairs[1], 1)):
            a, i, b, j = left
            assert tuple(right) == (raw[a][i + 1], raw[b][j + 1])
            phase_balance[(a, i % 16)] -= weight * direction
            phase_balance[(b, j % 16)] += weight * direction
            glyph_balance[right[0]] -= weight * direction
            glyph_balance[right[1]] += weight * direction
        public.append({"weight": weight, "pairs": [base, current], "glyphs": glyph_pairs})
    assert all(value == 0 for value in phase_balance.values())
    assert [value % N for value in glyph_balance] == [(int(g == u) - int(g == v)) % N for g in range(N)]
    return public


def audit_scope(raw, pairs, independent=True):
    buckets = defaultdict(list)
    for pair in sorted(pairs):
        a, i, b, j = pair
        assert i < (len(raw[a]) - 1) // 16 * 16 and j < (len(raw[b]) - 1) // 16 * 16
        buckets[phase(pair)].append(pair)
    equations = [(group[0], pair) for group in buckets.values() for pair in group[1:]]
    unequal = next(((p, q) for p, q in equations if difference(raw, p) != difference(raw, q)), None)
    if independent:
        assert bool(unequal) == any(
            difference(raw, p) != difference(raw, q)
            for group in buckets.values() for p, q in combinations(group, 2)
        )
    relations = [relation(raw, p, q) for p, q in equations]
    basis = sparse_basis(relations)
    collisions = collect_equal_signatures([residue({g: 1}, basis)[0] for g in range(N)])
    if independent:
        assert reverse_dense_signatures(relations) == (len(basis), collisions)
    witness = None
    if collisions:
        u, v = collisions[0][:2]
        remainder, combo = residue({u: 1, v: N - 1}, basis)
        assert not remainder and combo
        witness = {"glyph_pair": [u, v], "terms": replay_certificate(raw, equations, combo, u, v)}
    return {
        "registered_pairs": len(pairs), "phase_buckets": len(buckets),
        "equations": len(relations), "relation_rank": len(basis),
        "sorted_witness": {
            "pairs": unequal,
            "glyphs": [arrow(raw, pair) for pair in unequal],
            "differences": [difference(raw, pair) for pair in unequal],
        } if unequal else None,
        "forced_pair_count": sum(len(g) * (len(g) - 1) // 2 for g in collisions),
        "forced_groups": collisions, "collision_witness": witness,
    }


def plant(lengths, pairs, seed, permute_chart):
    rng = random.Random(seed)
    neighbors = {(name, i): set() for name, length in lengths.items() for i in range(length - 1)}
    for a, i, b, j in pairs:
        neighbors[(a, i)].add((b, j))
        neighbors[(b, j)].add((a, i))
    source = {}
    for start in neighbors:
        if start in source:
            continue
        value = rng.randrange(N)
        frontier = [start]
        while frontier:
            site = frontier.pop()
            if site not in source:
                source[site] = value
                frontier.extend(sorted(neighbors[site]))
    chart = list(range(N))
    if permute_chart:
        rng.shuffle(chart)
    phases = {name: [rng.randrange(N) for _ in range(16)] for name in lengths}
    out = {
        name: [124 - m] + [
            chart[(source[(name, i)] + phases[name][i % 16]) % N] for i in range(length - 1)
        ]
        for m, (name, length) in enumerate(lengths.items())
    }
    back = {glyph: rank for rank, glyph in enumerate(chart)}
    replayed = {
        (name, i): (back[glyph] - phases[name][i % 16]) % N
        for name, row in out.items() for i, glyph in enumerate(row[1:])
    }
    assert replayed == source
    assert all(replayed[(a, i)] == replayed[(b, j)] for a, i, b, j in pairs)
    return out


def swap_arrows(raw, p, q):
    a, i, b, j = p
    _, k, _, l = q
    assert phase(p) == phase(q) and k - i == l - j == 16
    forbidden = {
        raw[panel][1 + pos + delta]
        for panel, pos in ((a, i), (a, k), (b, j), (b, l)) for delta in (-1, 1)
    }
    u, v = sorted(set(range(N)) - forbidden)[:2]
    out = {panel: row.copy() for panel, row in raw.items()}
    out[a][1 + i], out[b][1 + j] = u, v
    out[a][1 + k], out[b][1 + l] = v, u
    return out


def relabel_packet(eyes, labels, fixed, seed):
    free = sorted(set(labels) - fixed)
    renamed = free.copy()
    random.Random(seed).shuffle(renamed)
    relabel = dict(zip(free, renamed))
    out = {panel: [relabel.get(glyph, glyph) for glyph in row] for panel, row in eyes.items()}
    assert all(row[:1 + PREFIX] == eyes[panel][:1 + PREFIX] for panel, row in out.items())
    assert len(set(relabel.values())) == len(free) and set(relabel.values()) == set(free)
    return out


def main():
    start = time.perf_counter()
    assert "## Follow-up 2 as fixed before running" in NOTE.read_text(encoding="utf-8")
    eyes = read_eyes()
    atlas = read_atlas()
    scopes = atlas_scopes(atlas)
    lengths = {panel: len(row) for panel, row in eyes.items()}
    plant_counts = {"sorted": 0, "permuted": 0, "swapped": 0}
    sorted_rejects_permuted_chart = 0
    for case in range(16):
        for arm in (0, 1):
            seed = SEED + 1600 + 10 * case + arm
            raw = plant(lengths, scopes["all"], seed, arm == 1)
            checks = {name: audit_scope(raw, pairs) for name, pairs in scopes.items()}
            assert not any(check["forced_pair_count"] for check in checks.values()), (case, arm)
            if arm == 0:
                assert not any(check["sorted_witness"] for check in checks.values())
                plant_counts["sorted"] += 1
            else:
                plant_counts["permuted"] += 1
                sorted_rejects_permuted_chart += checks["all"]["sorted_witness"] is not None
                p = min(scopes["P01"])
                a, i, b, j = p
                q = (a, i + 16, b, j + 16)
                assert q in scopes["P01"]
                negative = audit_scope(swap_arrows(raw, p, q), scopes["P01"])
                assert negative["collision_witness"] and negative["sorted_witness"]
                plant_counts["swapped"] += 1
    labels = sorted({glyph for row in eyes.values() for glyph in row[1:]})
    assert labels == list(range(N)), "Sorted W004 chart is not 0–82"
    observed = {name: audit_scope(eyes, pairs) for name, pairs in scopes.items()}
    rng = random.Random(SEED + 2000)
    fixed = {glyph for row in eyes.values() for glyph in row[:1 + PREFIX]}
    relabel_log = []
    for i in range(39):
        seed = rng.getrandbits(64)
        raw = relabel_packet(eyes, labels, fixed, seed)
        rejected = []
        for name, pairs in scopes.items():
            check = audit_scope(raw, pairs, independent=False)
            assert check["forced_pair_count"] == observed[name]["forced_pair_count"], (i, name)
            if check["sorted_witness"]:
                rejected.append(name)
        relabel_log.append({"seed": seed, "sorted_rejected": rejected})
    receipt = {
        "command": "python3 -B scripts/work/W182/periodic_copies.py",
        "inputs": [pin(CSV), pin(MESSAGES), pin(ATLAS)], "plants": plant_counts,
        "sorted_rejects_permuted_chart": sorted_rejects_permuted_chart,
        "relabel_fixed_glyphs": sorted(fixed), "relabels": relabel_log, "scopes": observed,
        "elapsed_seconds": time.perf_counter() - start,
    }
    write_json(RESULTS / "periodic_copies.json", receipt)
    print(plant_counts, "fixed relabel glyphs", len(fixed))
    for name, details in observed.items():
        witness = details["collision_witness"]
        print(name, details["equations"], details["relation_rank"], bool(details["sorted_witness"]),
              details["forced_pair_count"],
              None if witness is None else (witness["glyph_pair"], len(witness["terms"])))
    print(f"{receipt['elapsed_seconds']:.3f} seconds")


if __name__ == "__main__":
    main()
