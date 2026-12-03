"""Refute putative copies even with unknown shifts for the driver letters."""

from collections import Counter, defaultdict, deque
from itertools import product
from random import Random
from time import perf_counter, process_time

import physical
from run import DRIVERS, RANKS, RESULT, json_bytes, load_corpus, load_passages, now


def combine(target, source, factor, modulus):
    for entry, value in source.items():
        updated = (target.get(entry, 0) + factor * value) % modulus
        if updated:
            target[entry] = updated
        else:
            target.pop(entry, None)


def letter_vector(arrows, coefficients, modulus):
    vector = {}
    for index, coefficient in coefficients.items():
        _, _, a, b = arrows[index]
        combine(vector, {a: 1}, coefficient, modulus)
        combine(vector, {b: -1}, coefficient, modulus)
    return vector


def reduce_vector(vector, basis, modulus):
    coefficients = {}
    vector = vector.copy()
    for pivot, (row, proof) in sorted(basis.items()):
        factor = vector.get(pivot, 0)
        if factor:
            combine(vector, row, -factor, modulus)
            combine(coefficients, proof, factor, modulus)
    return vector, coefficients


def paths_and_basis(arrows, modulus):
    graph = defaultdict(list)
    for index, (left, right, _, _) in enumerate(arrows):
        if left != right:
            graph[left].append((right, index, 1))
            graph[right].append((left, index, -1))
    paths = {}
    groups = []
    basis = {}
    for start in graph:
        if start in paths:
            continue
        paths[start] = {}
        queue = deque([start])
        group = [start]
        while queue:
            node = queue.popleft()
            for other, index, sign in graph[node]:
                route = paths[node].copy()
                combine(route, {index: sign}, 1, modulus)
                if other not in paths:
                    paths[other] = route
                    queue.append(other)
                    group.append(other)
                    continue
                combine(route, paths[other], -1, modulus)
                if not route:
                    continue
                vector = letter_vector(arrows, route, modulus)
                remainder, prior = reduce_vector(vector, basis, modulus)
                if not remainder:
                    continue
                combine(route, prior, -1, modulus)
                pivot = min(remainder)
                scale = pow(remainder[pivot], -1, modulus)
                basis[pivot] = (
                    {entry: (coefficient * scale) % modulus for entry, coefficient in remainder.items()},
                    {entry: (coefficient * scale) % modulus for entry, coefficient in route.items()},
                )
        groups.append(group)
    return paths, groups, basis


def certificate(arrows, modulus):
    for index, (left, right, a, b) in enumerate(arrows):
        if left != right and a == b:
            return left, right, {index: 1}
    paths, components, basis = paths_and_basis(arrows, modulus)
    for component in components:
        occupant = {}
        for node in component:
            vector = letter_vector(arrows, paths[node], modulus)
            remainder, prior = reduce_vector(vector, basis, modulus)
            signature = tuple(sorted(remainder.items()))
            if signature not in occupant:
                occupant[signature] = node, prior
                continue
            other, other_prior = occupant[signature]
            witness = paths[node].copy()
            combine(witness, paths[other], -1, modulus)
            combine(witness, prior, -1, modulus)
            combine(witness, other_prior, 1, modulus)
            return other, node, witness
    return None


def verify_identity(arrows, proof, modulus):
    """Expand the actual four-variable edge equations without elimination."""
    left, right, coefficients = proof
    glyphs = Counter()
    shifts = Counter()
    assert left != right and coefficients
    for index, weight in coefficients.items():
        source, target, source_letter, target_letter = arrows[index]
        assert source != target
        glyphs[source] -= weight
        glyphs[target] += weight
        shifts[source_letter] -= weight
        shifts[target_letter] += weight
    assert {label: n % modulus for label, n in glyphs.items() if n % modulus} == {
        left: modulus - 1, right: 1,
    }
    assert all(n % modulus == 0 for n in shifts.values())
    # Show that the two distinguished endpoints are in the same bank.
    components = [{left}]
    while True:
        reached = components[-1].copy()
        for i in coefficients:
            u, v, _, _ = arrows[i]
            if u in reached or v in reached:
                reached.update((u, v))
        if reached == components[-1]:
            break
        components.append(reached)
    assert right in reached


def oracle_assignment(arrows, assigned, modulus):
    labels = sorted({rank for u, v, _, _ in arrows if u != v for rank in (u, v)})
    neighbors = dict.fromkeys(labels, ())
    for u, v, _, _ in arrows:
        if u != v:
            neighbors[u] += (v,)
            neighbors[v] += (u,)
    components = []
    unvisited = set(labels)
    while unvisited:
        stack = [unvisited.pop()]
        group = []
        while stack:
            node = stack.pop()
            group.append(node)
            for other in neighbors[node]:
                if other in unvisited:
                    unvisited.remove(other)
                    stack.append(other)
        components.append(group)

    for coords in product(range(modulus), repeat=len(labels)):
        values = dict(zip(labels, coords))
        if any(len({values[node] for node in component}) != len(component)
               for component in components):
            continue
        if all((values[v] - values[u] - assigned[a] + assigned[b]) % modulus == 0
               for u, v, a, b in arrows if u != v):
            return True
    return False


def toy_controls():
    outcomes = Counter()
    for i in range(250):
        seed = 126700 + i
        rng = Random(seed)
        arrows = [tuple(rng.randrange(3) for _ in range(4)) for _ in range(rng.randrange(1, 8))]
        proof = certificate(arrows, 3)
        if proof:
            verify_identity(arrows, proof, 3)
        legal_count = sum(oracle_assignment(arrows, assignment, 3)
                          for assignment in product(range(3), repeat=3))
        legal = legal_count > 0
        assert not legal or proof is None
        outcomes[f"certificate={bool(proof)},oracle_legal={legal}"] += 1
    return outcomes


def driver_arrows(left, right, start_a, start_b, driver, phase_a=0, phase_b=0):
    width = len(driver)
    return tuple(
        (u, v, driver[(start_a + j + phase_a) % width], driver[(start_b + j + phase_b) % width])
        for j, (u, v) in enumerate(zip(left, right))
    )


def grade(arrows):
    proof = certificate(arrows, 41)
    if proof is not None:
        verify_identity(arrows, proof, 41)
    return proof


def controls(passages):
    results = []
    for index in range(8):
        rng = Random(126400 + index)
        shift_rng = Random(126800 + index)
        driver = DRIVERS[index % len(DRIVERS)]
        chart = list(RANKS)
        rng.shuffle(chart)
        rows = physical.swapped_rows(tuple(chart))
        shifts = {letter: shift_rng.randrange(41) for letter in dict.fromkeys(driver)}
        excluded = 0
        for _, _, a, _, b, length, _, _ in passages:
            plain = [rng.randrange(83) for _ in range(length)]
            left = [rows[shifts[driver[(a + j) % len(driver)]]][rank] for j, rank in enumerate(plain)]
            right = [rows[shifts[driver[(b + j) % len(driver)]]][rank] for j, rank in enumerate(plain)]
            null_labels = list(RANKS)
            rng.shuffle(null_labels)
            null_right = [null_labels[label] for label in right]
            assert grade(driver_arrows(left, right, a, b, driver)) is None
            excluded += grade(driver_arrows(left, null_right, a, b, driver)) is not None
        results.append({
            "seed": 126800 + index, "chart_source_seed": 126400 + index, "driver": driver,
            "true_copies": len(passages), "renamed_right_rejected": excluded,
        })
    return results


def public_witness(proof, arrows, phase_a, phase_b, a, b):
    left, right, coefficients = proof
    return {
        "phases": [phase_a, phase_b], "forcing_collision": [left, right],
        "weights": [[i, a + i, b + i, *arrows[i], value] for i, value in sorted(coefficients.items())],
    }


def scan_driver(cipher, passages, driver):
    windows = {}
    for key, left, a, right, b, length, _, _ in passages:
        left_slice, right_slice = cipher[left][a:a + length], cipher[right][b:b + length]
        trials = []
        representatives = {}
        for alpha in range(len(driver)):
            row = []
            for beta in range(len(driver)):
                arrows = driver_arrows(left_slice, right_slice, a, b, driver, alpha, beta)
                proof = grade(arrows)
                steps = len(proof[2]) if proof else 0
                row.append(steps)
                if steps and steps not in representatives:
                    representatives[steps] = public_witness(proof, arrows, alpha, beta, a, b)
            trials.append(row)
        counts = Counter(n for row in trials for n in row)
        windows[key] = {
            "fixed_clock_certificate_size": trials[0][0],
            "counts_by_certificate_size": counts,
            "phase_matrix": trials,
            "witness_examples_by_size": representatives,
        }
    return windows


def main():
    start, wall, cpu = now(), perf_counter(), process_time()
    tiny = toy_controls()
    passages = load_passages()
    known = controls(passages)
    _, cipher = load_corpus()
    result = {
        "start_utc": start, "toy_controls": tiny, "known_copies": known,
        "eye": {driver: scan_driver(cipher, passages, driver) for driver in DRIVERS},
    }
    result["end_utc"] = now()
    result["wall_seconds"] = perf_counter() - wall
    result["cpu_seconds"] = process_time() - cpu
    (RESULT / "symbolic.json").write_bytes(json_bytes(result))


if __name__ == "__main__":
    main()
