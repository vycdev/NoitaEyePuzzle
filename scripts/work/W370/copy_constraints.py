"""Check published copy windows under the W370 recurrence without fitting a chart."""

import random
from collections import defaultdict, deque
from itertools import combinations, product
from time import perf_counter

import run

ORIGINAL = (
    ("E1", 52, "E2", 64, 25), ("W1", 61, "E2", 36, 25), ("W1", 28, "E2", 33, 28),
    ("W1", 59, "E2", 69, 27), ("W1", 31, "E2", 71, 25), ("E3", 62, "E4", 71, 28),
    ("E3", 62, "W4", 74, 28), ("E3", 62, "E5", 72, 28), ("E4", 67, "W4", 70, 34),
    ("E4", 81, "W4", 84, 26), ("E4", 56, "E5", 57, 33), ("E4", 67, "E5", 68, 30),
    ("E4", 70, "E5", 71, 28), ("E4", 71, "E5", 72, 28), ("W4", 67, "E5", 65, 33),
    ("W4", 73, "E5", 71, 28), ("W4", 74, "E5", 72, 28), ("W4", 33, "E5", 32, 33),
)
RETAINED = (8, 10, 14, 17)
TRIMMED = tuple((left, a + 4, right, b + 4, size - 8)
                for i, (left, a, right, b, size) in enumerate(ORIGINAL) if i in RETAINED)
PLANT_SEED = 20261209370
NULL_SEED = 20261210370


def add(row, other, factor, prime):
    for column, value in other.items():
        term = (row.get(column, 0) + factor*value) % prime
        if term:
            row[column] = term
        else:
            row.pop(column, None)


def row_reduce(row, basis, prime):
    result = row.copy()
    used = {}
    for key in sorted(basis):
        factor = result.get(key, 0)
        if factor:
            ref, provenance = basis[key]
            add(result, ref, -factor, prime)
            add(used, provenance, factor, prime)
    return result, used


def insert(row, provenance, basis, prime):
    if not row:
        return
    pivot = min(row)
    inverse = pow(row[pivot], -1, prime)
    basis[pivot] = (
        {c: (v*inverse) % prime for c, v in row.items()},
        {c: (v*inverse) % prime for c, v in provenance.items()},
    )


def graph_collisions(arrows, prime):
    adjacency = defaultdict(list)
    codes = defaultdict(dict)
    components = {}
    for a, b, clock in arrows:
        adjacency[a].append((b, clock, 1))
        adjacency[b].append((a, clock, -1))
    for root in sorted(adjacency):
        if root in components:
            continue
        components[root] = root
        ready = deque([root])
        while ready:
            a = ready.popleft()
            for b, clock, sign in adjacency[a]:
                if b in components:
                    continue
                codes[b] = codes[a].copy()
                add(codes[b], {clock: 1}, sign, prime)
                components[b] = root
                ready.append(b)
    restrictions = {}
    for a, b, clock in arrows:
        condition = codes[b].copy()
        add(condition, codes[a], -1, prime)
        add(condition, {clock: 1}, -1, prime)
        residual, _ = row_reduce(condition, restrictions, prime)
        insert(residual, {}, restrictions, prime)
    groups = defaultdict(list)
    for glyph in sorted(adjacency):
        normal, _ = row_reduce(codes[glyph], restrictions, prime)
        groups[components[glyph], tuple(sorted(normal.items()))].append(glyph)
    return {pair for glyphs in groups.values() for pair in combinations(glyphs, 2)}


def incidence_row(arrow, prime):
    a, b, clock = arrow
    row = {clock: prime - 1}
    add(row, {a: 1}, -1, prime)
    add(row, {b: 1}, 1, prime)
    return row


def incidence_collisions(arrows, prime):
    vertices = sorted({value for a, b, _ in arrows for value in (a, b)})
    basis = {}
    for index, arrow in enumerate(arrows):
        residual, used = row_reduce(incidence_row(arrow, prime), basis, prime)
        provenance = {index: 1}
        add(provenance, used, -1, prime)
        insert(residual, provenance, basis, prime)
    collisions = set()
    first = None
    for a, b in combinations(vertices, 2):
        residual, proof = row_reduce({a: prime - 1, b: 1}, basis, prime)
        if not residual:
            collisions.add((a, b))
            if first is None:
                first = {"glyph_pair": (a, b), "coefficients": sorted(proof.items())}
    return collisions, first


def verify_proof(proof, arrows, prime):
    row = {}
    for index, weight in proof["coefficients"]:
        a, b, clock = arrows[index]
        for column, value in ((a, -weight), (b, weight), (clock, -weight)):
            row[column] = (row.get(column, 0) + value) % prime
    a, b = proof["glyph_pair"]
    assert a != b and {key: value for key, value in row.items() if value} == {a: prime - 1, b: 1}


def arrow_rows(windows, field=83):
    return tuple((a, b, field + 5*i + t % 5)
                 for i, window in enumerate(windows) for t, (a, b) in enumerate(window))


def certify(arrows, prime):
    graph = graph_collisions(arrows, prime)
    algebra, first = incidence_collisions(arrows, prime)
    assert graph == algebra
    if first is not None:
        verify_proof(first, arrows, prime)
    return {"arrows": len(arrows), "forced_equal_pairs": len(graph), "first_proof": first}


def exhaustive(arrows, prime, labels):
    same = set(combinations(range(labels), 2))
    used_vertices = {v for a, b, _ in arrows for v in (a, b)}
    same = {pair for pair in same if all(v in used_vertices for v in pair)}
    for coordinates in product(range(prime), repeat=labels):
        differences = {}
        for a, b, clock in arrows:
            delta = (coordinates[b] - coordinates[a]) % prime
            known = differences.setdefault(clock, delta)
            if known != delta:
                break
        else:
            same = {pair for pair in same if coordinates[pair[0]] == coordinates[pair[1]]}
    return same


def emit(plain, chart, registers, increment):
    wire = []
    for t, p in enumerate(plain):
        lane = t % 5
        q = (p + registers[lane]) % 83
        wire.append(chart[q])
        registers[lane] = (q + increment) % 83
    return wire


def qualify():
    rng = random.Random(PLANT_SEED)
    cases_by_prime = {3: 0, 5: 0}
    for trial in range(128):
        prime = 3 if trial % 2 == 0 else 5
        count = rng.randrange(1, 15)
        arrows = tuple((rng.randrange(prime), rng.randrange(prime), rng.randrange(prime, prime + 4))
                       for _ in range(count))
        oracle = exhaustive(arrows, prime, prime)
        assert graph_collisions(arrows, prime) == oracle
        assert incidence_collisions(arrows, prime)[0] == oracle
        cases_by_prime[prime] += 1
    proofs = []
    for case in range(16):
        chart = list(range(83))
        rng.shuffle(chart)
        increment = rng.randrange(83)
        copied_windows = []
        for i, (_, _, _, _, size) in enumerate(TRIMMED):
            prose = run.PROSE["FI" if (case + i) % 2 else "EN"]
            start = rng.randrange(0, len(prose) - size + 1)
            plain = [run.model.RANK[c] for c in prose[start:start+size]]
            first = emit(plain, chart, rng.choices(range(83), k=5), increment)
            second = emit(plain, chart, rng.choices(range(83), k=5), increment)
            chart_index = {glyph: q for q, glyph in enumerate(chart)}
            for side in (first, second):
                recovered = [(chart_index[b] - chart_index[a] - increment) % 83
                             for a, b in zip(side, side[5:])]
                assert recovered == plain[5:]
            copied_windows.append(tuple(zip(first, second)))
        proofs.append(certify(arrow_rows(copied_windows), 83))
        assert proofs[-1]["first_proof"] is None
    forced = certify(((4, 17, 83), (17, 4, 83)), 83)
    assert forced["forced_equal_pairs"] == 1
    return {"tiny_cases_by_field": cases_by_prime, "supplied_copy_packets": len(proofs),
            "supplied_copy_windows": 4 * len(proofs), "reverse_arrow_control": forced}


def slices(packet, coordinates):
    named = dict(zip(run.NICKNAMES, packet))
    groups = []
    for left, a, right, b, size in coordinates:
        zipped = tuple(zip(named[left][a:a+size], named[right][b:b+size]))
        assert len(zipped) == size
        assert len(set(zipped)) == len({x for x, _ in zipped}) == len({y for _, y in zipped})
        groups.append(zipped)
    return tuple(groups)


def verify_using_physical(proof, physical, coordinates):
    if proof is None:
        return
    named = dict(zip(run.NICKNAMES, physical))
    rebuilt = []
    for left, a, right, b, size in coordinates:
        window = []
        for label, start in ((left, a), (right, b)):
            _, sites, _, rows = named[label]
            window.append([int("".join(str(rows[r][c]) for r, c in site), 5)
                           for site in sites[start+1:start+size+1]])
        rebuilt.append(tuple(zip(*window)))
    verify_proof(proof, arrow_rows(rebuilt), 83)


def main():
    start_utc, start = run.now(), perf_counter()
    qualification = qualify()
    eyes, _, _, physical = run.read_eyes()
    records = {}
    for label, coordinates in (("original", ORIGINAL), ("trimmed", TRIMMED)):
        windows = slices(eyes, coordinates)
        individual = []
        for coordinate, window in zip(coordinates, windows):
            result = certify(arrow_rows((window,)), 83)
            verify_using_physical(result["first_proof"], physical, (coordinate,))
            individual.append(result)
        pooled = certify(arrow_rows(windows), 83)
        verify_using_physical(pooled["first_proof"], physical, coordinates)
        records[label] = {"coordinates": coordinates, "individual": individual, "pooled": pooled}
    rng = random.Random(NULL_SEED)
    controls = []
    retained = slices(eyes, TRIMMED)
    for _ in range(39):
        sample = tuple(tuple(rng.sample(window, len(window))) for window in retained)
        checks = [certify(arrow_rows((window,)), 83)["forced_equal_pairs"] for window in sample]
        pooled = certify(arrow_rows(sample), 83)["forced_equal_pairs"]
        controls.append({"individual_collisions": checks, "pooled_collisions": pooled})
    run.dump(run.RESULTS / "copies.json", {
        "start_utc": start_utc, "end_utc": run.now(), "wall_seconds": perf_counter() - start,
        "plant_seed": PLANT_SEED, "null_seed": NULL_SEED, "qualification": qualification,
        "eyes": records, "retained_control": controls,
    })
    print({name: [r["forced_equal_pairs"] for r in record["individual"]]
           + [record["pooled"]["forced_equal_pairs"]] for name, record in records.items()})


if __name__ == "__main__":
    main()
