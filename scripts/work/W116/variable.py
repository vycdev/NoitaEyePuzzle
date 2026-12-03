#!/usr/bin/env python3
"""Linear obstructions for variable outer steps synchronized to the inner period."""

from collections import defaultdict
from itertools import combinations, product
from random import Random
from time import process_time

import closure
import main
import replay


N = main.N
PERIOD = 15
ARMS = ("shared", "shared_body_origins", "split_body_origins")


def increment(a, b, offset, body_origins):
    row = [0] * (PERIOD + (len(main.LENGTHS) if body_origins else 0))
    source_period, source_residue = divmod(a[1] + offset, PERIOD)
    target_period, target_residue = divmod(b[1] + offset, PERIOD)
    row[0] = target_period - source_period
    if target_residue:
        row[target_residue] += 1
    if source_residue:
        row[source_residue] -= 1
    if body_origins:
        row[PERIOD + b[0]] += 1
        row[PERIOD + a[0]] -= 1
    return tuple(row)


def field_row(source, target, delta, label_column):
    row = [0] * len(label_column) + [-v for v in delta]
    row[label_column[source]] -= 1
    row[label_column[target]] += 1
    return row


def reduce_rows(equations, modulus):
    """Dense elimination keeps the original row combination used at each pivot."""
    labels = sorted({c for _, a, b, _ in equations for c in (a, b)})
    label_column = {label: i for i, label in enumerate(labels)}
    width = len(labels) + len(equations[0][3]) if equations else 0
    basis = {}

    def normal(row, track=False):
        provenance = {}
        for pivot, (terms, links) in sorted(basis.items()):
            value = row[pivot]
            if value:
                for i in range(pivot, width):
                    row[i] = (row[i] - value * terms[i]) % modulus
                if track:
                    for i, scale in links.items():
                        provenance[i] = (provenance.get(i, 0) + value * scale) % modulus
        return row, {i: scale for i, scale in provenance.items() if scale}

    for i, a, b, delta in equations:
        original = [v % modulus for v in field_row(a, b, delta, label_column)]
        row, provenance = normal(original, track=True)
        pivot = next((j for j, v in enumerate(row) if v), None)
        if pivot is None:
            continue
        inverse = pow(row[pivot], -1, modulus)
        links = {k: -scale * inverse % modulus for k, scale in provenance.items()}
        links[i] = inverse
        basis[pivot] = ([inverse * v % modulus for v in row], links)
    classes = defaultdict(list)
    for i, label in enumerate(labels):
        coordinate = [0] * width
        coordinate[i] = 1
        row, _ = normal(coordinate)
        classes[tuple(row)].append(label)
    forced = {pair for same in classes.values() for pair in combinations(same, 2)}
    proof = None
    if forced:
        first, last = min(forced)
        expr = [0] * width
        expr[label_column[first]], expr[label_column[last]] = -1 % modulus, 1
        row, provenance = normal(expr, track=True)
        assert not any(row) and provenance
        proof = {"source": first, "target": last, "equation_terms": sorted(provenance.items())}
    return len(basis), forced, proof


def graph_oracle(equations, modulus):
    """Independent elimination of clock-only cycle laws after taking graph paths."""
    neighbors = defaultdict(list)
    for _, a, b, shift in equations:
        neighbors[a].append((b, shift))
        neighbors[b].append((a, tuple(-v for v in shift)))
    if not equations:
        return 0, set()
    offsets = {}
    groups, closed_rows = [], []
    for root in sorted(neighbors):
        if root in offsets:
            continue
        group = [root]
        offsets[root] = (0,) * len(equations[0][3])
        for a in group:
            for b, shift in neighbors[a]:
                value = tuple((x + y) % modulus for x, y in zip(offsets[a], shift))
                if b not in offsets:
                    offsets[b] = value
                    group.append(b)
                else:
                    closed_rows.append(tuple((p - q) % modulus for p, q in zip(value, offsets[b])))
        groups.append(sorted(group))
    pivots, reduced = [], []
    for column in range(len(equations[0][3]) - 1, -1, -1):
        chosen = next((row for row in closed_rows if row[column]), None)
        if chosen is None:
            continue
        unit = tuple(v * pow(chosen[column], -1, modulus) % modulus for v in chosen)
        closed_rows = [tuple((a - row[column] * b) % modulus for a, b in zip(row, unit))
                       for row in closed_rows if row[column] or any(row)]
        pivots.append(column)
        reduced.append(unit)
    forced = set()
    for group in groups:
        buckets = defaultdict(list)
        for a in group:
            row = offsets[a]
            for column, unit in zip(pivots, reduced):
                value = row[column]
                if value:
                    row = tuple((p - value * q) % modulus for p, q in zip(row, unit))
            buckets[row].append(a)
        forced.update(pair for group in buckets.values() for pair in combinations(group, 2))
    return len(reduced) + len(offsets) - len(groups), forced


def verify_coefficients(proof, by_id, modulus):
    coeff = defaultdict(int)
    for index, scale in proof["equation_terms"]:
        a, b, row = by_id[index]
        assert 0 < scale < modulus
        coeff["glyph", a] -= scale
        coeff["glyph", b] += scale
        for column, entry in enumerate(row):
            coeff["time", column] -= scale * entry
    nonzero = {column: v % modulus for column, v in coeff.items() if v % modulus}
    assert nonzero == {("glyph", proof["source"]): modulus - 1, ("glyph", proof["target"]): 1}


def tiny():
    rng = Random("W116/E/tiny")
    assignments = tuple(product(range(5), repeat=5))
    counts = defaultdict(int)
    for i in range(96):
        equations = [(j, rng.randrange(3), rng.randrange(3), (rng.randrange(5), rng.randrange(5)))
                     for j in range(i % 11)]
        rank, forced, proof = reduce_rows(equations, 5)
        assert (rank, forced) == graph_oracle(equations, 5)
        expected = set(combinations(range(3), 2))
        solutions, injections = 0, 0
        for row in assignments:
            if all((row[b] - row[a] - k * row[3] - l * row[4]) % 5 == 0
                   for _, a, b, (k, l) in equations):
                expected = {p for p in expected if row[p[0]] == row[p[1]]}
                solutions += 1
                injections += len(set(row[:3])) == 3
        assert expected == forced
        assert solutions == 5 ** (5 - rank)
        if proof:
            verify_coefficients(proof, {j: (a, b, delta) for j, a, b, delta in equations}, 5)
            assert injections == 0
        counts["graphs"] += 1
        counts["literal_assignments"] += len(assignments)
        counts["forced_equal"] += bool(forced)
        counts["injectable"] += injections > 0
    return dict(counts)


def clock_for_replay(a, b, offset, body_origins):
    size = PERIOD + (len(main.LENGTHS) if body_origins else 0)

    def term(cell):
        body, tick = cell
        residue, turns = offset, 0
        for _ in range(tick):
            residue += 1
            if residue == PERIOD:
                turns += 1
                residue = 0
        out = [turns] + [int(residue == r) for r in range(1, PERIOD)]
        if body_origins:
            out.extend(int(body == i) for i in range(len(main.LENGTHS)))
        assert len(out) == size
        return out

    return tuple(y - x for x, y in zip(term(a), term(b)))


def cohort(pairs, closed, regmap, bodies, physical, arm, offset):
    inner = main.clock_for(offset)
    separate = arm == "split_body_origins"
    body_origins = arm != "shared"
    replica = main.stepped_for(offset)
    blocks = [[] for _ in range(3 if separate else 1)]
    for i, (a, b, _) in enumerate(closed):
        setting = inner[a[0]][a[1]]
        if setting != inner[b[0]][b[1]]:
            continue
        assert setting == replica[a[0]][a[1]] == replica[b[0]][b[1]]
        blocks[setting if separate else 0].append((i, bodies[a[0]][a[1]], bodies[b[0]][b[1]],
                                                  increment(a, b, offset, body_origins)))
    results = []
    for equations in blocks:
        rank, forced, proof = reduce_rows(equations, N)
        assert (rank, forced) == graph_oracle(equations, N)
        if proof:
            raw_eqs = {}
            for i, _ in proof["equation_terms"]:
                a, b, _ = closed[i]
                closure.check_physical_path(closed[i], pairs, regmap)
                raw_eqs[i] = (physical[a[0]][a[1]], physical[b[0]][b[1]],
                              clock_for_replay(a, b, offset, body_origins))
            verify_coefficients(proof, raw_eqs, N)
        results.append({"rank": rank, "forced_pairs": len(forced), "proof": proof, "equations": len(equations)})
    return results


def planted(pairs, groups, offset, seed):
    rng = Random(seed)
    cells = tuple((b, t) for b, length in enumerate(main.LENGTHS) for t in range(length))
    links = main.components(cells, ((p[0], p[1]) for p in pairs))
    tokens = {cell: token for group in links for token in [rng.randrange(N)] for cell in group}
    assert all(tokens[a] == tokens[b] for a, b, _ in pairs)
    plans = {}
    inner = [rng.sample(range(N), N) for _ in range(3)]
    for arm in ARMS:
        stages = 3 if arm == "split_body_origins" else 1
        wheels = [rng.sample(range(N), N) for _ in range(stages)]
        jumps = [tuple(rng.randrange(1, N) for _ in range(PERIOD)) for _ in range(stages)]
        body_origins = [[rng.randrange(N) if arm != "shared" else 0 for _ in main.LENGTHS] for _ in range(stages)]
        cipher = []
        for b, length in enumerate(main.LENGTHS):
            body = []
            decks = []
            for stage in range(stages):
                start = (sum(jumps[stage][:offset]) + body_origins[stage][b]) % N
                decks.append(wheels[stage][start:] + wheels[stage][:start])
            for t, setting in enumerate(replay.stepped_clock(length, offset)):
                stage = setting if stages == 3 else 0
                q, r = divmod(t + offset, PERIOD)
                displacement = q * sum(jumps[stage]) + sum(jumps[stage][:r]) + body_origins[stage][b]
                label = wheels[stage][(displacement + inner[setting][tokens[b, t]]) % N]
                assert label == decks[stage][inner[setting][tokens[b, t]]]
                body.append(label)
                for g in range(stages):
                    leap = jumps[g][r]
                    decks[g] = decks[g][leap:] + decks[g][:leap]
            cipher.append(tuple(body))
        plans[arm] = tuple(cipher)
    return plans


def run():
    start = process_time()
    atlas, pairs, groups, regmap, _ = main.load_geometry()
    closed, _ = closure.closed_pairs(pairs, regmap)
    oracle = tiny()
    plants = []
    for i, offset in enumerate((0, 1, 2, 3, 4, 14)):
        packet = planted(pairs, groups, offset, f"W116/E/plant/{i}")
        trials = {arm: cohort(pairs, closed, regmap, packet[arm], packet[arm], arm, offset) for arm in ARMS}
        assert all(not graph["forced_pairs"] for graphs in trials.values() for graph in graphs)
        plants.append({"offset": offset, "arms": trials})
    raw, bodies, physical = main.load_eye()
    deadline = process_time() + 240
    phases = []
    for offset in main.PHASES:
        if process_time() >= deadline:
            break
        phases.append({"offset": offset,
                       "arms": {arm: cohort(pairs, closed, regmap, bodies, physical, arm, offset) for arm in ARMS}})
    result = {"atlas_sha256": main.digest(atlas), "input_sha256": {path: main.digest(data) for path, data in raw.items()},
              "plants": plants, "tiny": oracle, "phases": phases, "status": "COMPLETE" if len(phases) == 15 else "CAP",
              "code_sha256": main.digest(main.Path(__file__).read_bytes()), "cpu_s": process_time() - start}
    main.dump("variable.json", result)
    print(f"variable: {result['status']}; {result['cpu_s']:.3f} CPU s")


if __name__ == "__main__":
    run()
