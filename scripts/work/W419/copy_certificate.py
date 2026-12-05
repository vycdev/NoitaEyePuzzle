"""Find algebraic contradictions to literal copies without assigning Eye ranks."""

import json
import random
from collections import Counter
from itertools import combinations, permutations, product
from time import perf_counter

import numpy as np

from relabel import copy_components
from trial import build_exposures, check_null, euler_packet, histogram_packet
from wheel import (
    HERE, MENU, NOTE, RESULTS, SIZES, cursor_schedule, eye_data, reference_schedule, sha,
    source_data, utc, write_json,
)

SEED = 2026120541903
P = 83
LIMIT = 720
GLOBAL_STARTS = np.array(list(product(range(12), repeat=2)), dtype=np.int16)
LOCAL_STARTS = np.array(list(product(range(12), repeat=4)), dtype=np.int16)


class Components:
    """A fixed spanning forest and every remaining edge, without rank values."""

    def __init__(self, labels):
        graph = {}
        for edge, (left, right) in enumerate(labels):
            graph.setdefault(left, []).append((right, edge, False))
            graph.setdefault(right, []).append((left, edge, True))
        unseen = set(graph)
        self.groups = []
        while unseen:
            root = min(unseen)
            vertices = [root]
            unseen.remove(root)
            tree, back = [], set()
            for u in vertices:
                for v, edge, reverse in graph[u]:
                    back.add(edge)
                    if v in unseen:
                        unseen.remove(v)
                        vertices.append(v)
                        tree.append((u, v, edge, reverse))
            all_edges = sorted(back)
            back.difference_update(edge for _, _, edge, _ in tree)
            self.groups.append((vertices, tree, sorted(back), all_edges))
        self.labels = labels


def edge_coefficients(setting, ordered_locations, schedules, beginnings, independent):
    parameters = np.array([setting.coefficients(i) for i in range(12)], dtype=np.int32)
    inverse_a = np.array([pow(int(a), -1, P) for a in parameters[:, 0]], dtype=np.int32)
    forward_a, forward_b, backward_a, backward_b = [], [], [], []
    for (p, i), (q, j) in ordered_locations:
        x, y = schedules[p][i], schedules[q][j]
        right_offset = 2 if independent else 0
        xi = (x.cursors[x.direction] + beginnings[:, x.direction]) % 12
        yi = (y.cursors[y.direction] + beginnings[:, right_offset + y.direction]) % 12
        ax, bx = parameters[xi].T
        ay, by = parameters[yi].T
        scale = (ay * inverse_a[xi]) % P
        reverse = (ax * inverse_a[yi]) % P
        forward_a.append(scale)
        forward_b.append((by - scale * bx) % P)
        backward_a.append(reverse)
        backward_b.append((bx - reverse * by) % P)
    return tuple(np.array(part, dtype=np.int32)
                 for part in (forward_a, forward_b, backward_a, backward_b))


def contradictions(forest, coefficients, prime):
    a, b, reverse_a, reverse_b = coefficients
    count = np.zeros(a.shape[1], dtype=np.int16)
    reasons = np.zeros_like(count, dtype=np.uint8)
    for vertices, tree, back, _ in forest.groups:
        root = vertices[0]
        u = {root: np.ones(a.shape[1], dtype=np.int32)}
        v = {root: np.zeros(a.shape[1], dtype=np.int32)}
        for left, right, edge, reverse in tree:
            a_edge, b_edge = (reverse_a[edge], reverse_b[edge]) if reverse else (a[edge], b[edge])
            u[right] = a_edge * u[left] % prime
            v[right] = (a_edge * v[left] + b_edge) % prime
        anchor_a, anchor_b = v[root].copy(), v[root].copy()
        bad = np.zeros(a.shape[1], dtype=np.uint8)
        for edge in back:
            left, right = forest.labels[edge]
            c = (u[right] - a[edge] * u[left]) % prime
            d = (a[edge] * v[left] + b[edge] - v[right]) % prime
            bad |= (c == 0) & (d != 0)
            bad |= (((anchor_a != 0) & (c != 0) &
                     ((anchor_a * d - c * anchor_b) % prime != 0)).astype(np.uint8) << 1)
            use = (anchor_a == 0) & (c != 0)
            anchor_a[use], anchor_b[use] = c[use], d[use]
        for left, right in combinations(vertices, 2):
            c, d = (u[left] - u[right]) % prime, (v[right] - v[left]) % prime
            bad |= (((c == 0) & (d == 0)).astype(np.uint8) << 2)
            bad |= (((anchor_a != 0) & ((anchor_a * d - c * anchor_b) % prime == 0)).astype(np.uint8) << 3)
        count += bad != 0
        reasons |= bad
    return count, reasons


def independent_elimination(forest, original_a, original_b, prime):
    """Row reduction on edge equations, with no affine tree or rank assignment."""
    failures = 0
    for vertices, _, _, edge_ids in forest.groups:
        n = len(vertices)
        index = {glyph: j for j, glyph in enumerate(vertices)}
        rows = []
        for edge in edge_ids:
            left, right = (index[g] for g in forest.labels[edge])
            row = [0] * n + [int(original_b[edge])]
            row[left] = -int(original_a[edge]) % prime
            row[right] = (row[right] + 1) % prime
            rows.append(row)
        basis = {}
        for j in range(n):
            pivot = next((i for i, row in enumerate(rows) if row[j]), None)
            if pivot is None:
                continue
            row = rows.pop(pivot)
            inverse = pow(row[j], -1, prime)
            unit = [value * inverse % prime for value in row]
            basis[j] = unit
            rows = [
                [(v - other[j] * p) % prime for v, p in zip(other, unit)]
                if other[j] else other for other in rows
            ]
        if any(row[-1] for row in rows):
            failures += 1
            continue
        for i, j in combinations(range(n), 2):
            query = [0] * (n + 1)
            query[i], query[j] = 1, prime - 1
            for pivot, unit in basis.items():
                if query[pivot]:
                    query = [(a - query[pivot] * b) % prime for a, b in zip(query, unit)]
            if not any(query):
                failures += 1
                break
    return failures


def flat_coefficients(scales, shifts, prime):
    inverse = [pow(a, -1, prime) for a in scales]
    return tuple(np.array(part, dtype=np.int32).reshape(-1, 1)
                 for part in (scales, shifts, inverse, [-a * b % prime for a, b in zip(inverse, shifts)]))


def tiny_suite():
    rng = random.Random(SEED)
    witnesses = (
        ([(0, 0)], [1], [1], 1),
        ([(0, 1)], [1], [0], 4),
        ([(0, 0), (0, 0)], [2, 2], [0, 1], 2),
        ([(0, 0), (0, 1)], [2, 2], [0, 0], 8),
    )
    for labels, a, b, reason in witnesses:
        tree = Components(labels)
        count, reasons = contradictions(tree, flat_coefficients(a, b, 5), 5)
        assert count[0] == independent_elimination(tree, a, b, 5) == 1
        assert reasons[0] & reason
    verified = [0, 0, 0]
    for _ in range(96):
        n = rng.randrange(3, 6)
        labels = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randrange(1, 10))]
        a, b = [rng.randrange(1, 5) for _ in labels], [rng.randrange(5) for _ in labels]
        tree = Components(labels)
        result, _ = contradictions(tree, flat_coefficients(a, b, 5), 5)
        assert result[0] == independent_elimination(tree, a, b, 5)
        options = list(permutations(range(5), n))
        solutions = sum(all((scale * c[x] + shift) % 5 == c[y]
                            for (x, y), scale, shift in zip(labels, a, b)) for c in options)
        assert not solutions or not result[0]
        verified[0] += len(options)
        verified[1] += solutions > 0
        verified[2] += int(not solutions and result[0] == 0)
    return dict(explicit=len(witnesses), random_cases=96, chart_enumerations=verified[0],
                feasible=verified[1], unclassified_unsat=verified[2])


def forest_for(packet, loci):
    return Components([(packet[p][i + 1], packet[q][j + 1]) for (p, i), (q, j) in loci])


def synthetic_positive(sources, schedules, atlas, global_loci):
    rng = random.Random(SEED + 100)
    checks = Counter()
    for language, data in sources.items():
        start, clear = 6 * 1018, {}
        for panel, size in zip(next(iter(schedules.values())), SIZES):
            clear[panel] = data[start:start + size]
            start += size
        for setting in MENU:
            visits = schedules[setting.name]
            chart = rng.sample(range(83), 83)
            for label, to_copy in (("pooled", global_loci), *atlas.items()):
                plain = copy_components(clear, to_copy)
                shared = [rng.randrange(12), rng.randrange(12)]
                starts = {p: shared for p in clear} if label == "pooled" else {
                    p: [rng.randrange(12), rng.randrange(12)] for p in clear
                }
                encoded = {}
                for p, seq in plain.items():
                    symbols = []
                    for rank, v in zip(seq, visits[p]):
                        a, b = setting.coefficients(v.cursors[v.direction] + starts[p][v.direction])
                        symbols.append(chart[(a * rank + b) % 83])
                    encoded[p] = (66, *symbols)
                first, second = (site[0] for site in to_copy[0])
                independent = label != "pooled"
                primers = starts[first] + starts[second] if independent else shared
                coeff = edge_coefficients(setting, to_copy, visits, np.array([primers]), independent)
                forest = forest_for(encoded, to_copy)
                assert contradictions(forest, coeff, P)[0][0] == 0
                assert independent_elimination(forest, coeff[0][:, 0], coeff[1][:, 0], P) == 0
                checks[language + ("-single" if independent else "-pooled")] += 1
    return dict(checks)


def summarized(values, reason):
    return dict(certified=int(np.count_nonzero(values)), tested=int(len(values)),
                component_counts={str(int(k)): int(v) for k, v in sorted(Counter(values).items())},
                reason_counts=[int(np.count_nonzero(reason & bit)) for bit in (1, 2, 4, 8)])


def main():
    before, clock = utc(), perf_counter()
    note = NOTE.read_text().split("### Follow-up 3", 1)[1].split("### Follow-up 4", 1)[0].strip()
    freeze = dict(utc=before, protocol_sha256=sha(note.encode()), seed=SEED, max_seconds=LIMIT,
                  scripts={s.name: sha(s.read_bytes()) for s in (HERE / "wheel.py", HERE / "trial.py",
                                                                 HERE / "relabel.py", HERE / "copy_certificate.py")})
    tiny = tiny_suite()
    sources, hashes = source_data()
    cells, _, reference, canonical, chart, passages, eye_hashes = eye_data()
    hashes.update(eye_hashes)
    sets, atlas = build_exposures(canonical, reference, passages)
    pooled = sets["atlas-unique"]
    schedules = {s.name: {p: tuple(cursor_schedule(panel[2:], s)) for p, panel in cells.items()}
                 for s in MENU}
    for s in MENU:
        assert schedules[s.name] == {p: tuple(reference_schedule(layout, s))
                                     for p, layout in reference.items()}
    positive = synthetic_positive(sources, schedules, atlas, pooled)
    rng = random.Random(SEED)
    audit, global_data, local_data, zero_coeff = Counter(), {}, {}, {}
    pool_tree = forest_for(canonical, pooled)
    local_forests = {row: forest_for(canonical, loci) for row, loci in atlas.items()}
    for setting in MENU:
        name, schedule = setting.name, schedules[setting.name]
        assert perf_counter() - clock < LIMIT
        coeff = edge_coefficients(setting, pooled, schedule, GLOBAL_STARTS, False)
        found, reason = contradictions(pool_tree, coeff, P)
        for i in range(len(GLOBAL_STARTS)):
            check = independent_elimination(pool_tree, coeff[0][:, i], coeff[1][:, i], P)
            assert check == found[i], (name, i, check, found[i])
            audit["pooled_rref"] += 1
        global_data[name] = summarized(found, reason) | {"zero_start": int(found[0])}
        zero_coeff[name] = tuple(part[:, :1] for part in coeff)
        local_data[name] = {}
        for row, loci in atlas.items():
            assert perf_counter() - clock < LIMIT
            tree = local_forests[row]
            coeff = edge_coefficients(setting, loci, schedule, LOCAL_STARTS, True)
            found, reason = contradictions(tree, coeff, P)
            samples = [0, len(LOCAL_STARTS) - 1, *rng.sample(range(1, len(LOCAL_STARTS) - 1), 12)]
            first = next((int(i) for i in np.flatnonzero(found)), None)
            if first is not None:
                samples.append(first)
            for i in samples:
                check = independent_elimination(tree, coeff[0][:, i], coeff[1][:, i], P)
                assert check == found[i], (name, row, i, check, found[i])
                audit["local_rref"] += 1
            local_data[name][row] = summarized(found, reason) | {
                "zero_start": int(found[0]),
                "first_certificate_start": None if first is None else LOCAL_STARTS[first].tolist(),
            }
    for _ in range(8):
        relabel = dict(zip(chart, rng.sample(chart, len(chart))))
        changed = {p: (66, *(relabel[g] for g in body[1:])) for p, body in canonical.items()}
        changed_tree = forest_for(changed, pooled)
        for name, coeff in zero_coeff.items():
            assert int(contradictions(changed_tree, coeff, P)[0][0]) == global_data[name]["zero_start"]
            audit["renaming"] += 1

    primary = json.loads((RESULTS / "primary.json").read_text())
    contextual = {}
    for family, generator in (("histogram", histogram_packet), ("euler", euler_packet)):
        contextual[family] = {s.name: [] for s in MENU}
        for entry in primary["null_details"][family]:
            assert perf_counter() - clock < LIMIT
            packet, _ = generator(canonical, entry["seed"])
            assert check_null(canonical, packet, family == "euler") == entry["changes"]
            assert sha(json.dumps(packet).encode()) == entry["sha256"]
            tree = forest_for(packet, pooled)
            for name, coeff in zero_coeff.items():
                result, _ = contradictions(tree, coeff, P)
                contextual[family][name].append(int(result[0]))
    receipt = dict(
        freeze=freeze, seconds=perf_counter() - clock, end_utc=utc(), hashes=hashes, tiny=tiny,
        positive=positive, audit=dict(audit), pooled=global_data, individual=local_data, null=contextual,
    )
    print(write_json(RESULTS / "copy_certificate.json", receipt))
    print(global_data)
    print({name: [(row, values["certified"]) for row, values in data.items()]
           for name, data in local_data.items()})
    print(tiny, positive, dict(audit))


if __name__ == "__main__":
    main()
