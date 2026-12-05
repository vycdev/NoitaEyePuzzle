"""Exact core deletions and small rank-error bounds for the broadest design."""

import argparse
import hashlib
import json
import random
from collections import Counter, defaultdict
from itertools import combinations, product
from time import perf_counter

from geometry import load_geometry, write_json
from linear import Basis, add_scaled, system
from relax import design_matrix, plant


FIELD = 83


def dependencies(rows, prime=FIELD):
    fit = Basis(prime)
    witnesses = []
    for i, row in enumerate(rows):
        residual, used, _ = fit.reduce(row)
        if residual:
            fit.feed(row, 0, i)
        else:
            proof = {i: 1}
            add_scaled(proof, used, -1, prime)
            witnesses.append(sorted(proof.items()))
    assert len(witnesses) + fit.rank == len(rows)
    return witnesses


def dot(relation, values, prime=FIELD):
    return sum(weight * values[i] for i, weight in relation) % prime


def build_profiles(columns, witnesses):
    endpoints = sorted({i for c in columns for i in (c.left, c.right)})
    pair_owner = {}
    for i, c in enumerate(columns):
        pair_owner.setdefault((c.left, c.right), i)
    sites = {i: [] for i in endpoints}
    pairs = {i: [] for i in pair_owner.values()}
    for proof in witnesses:
        left_right = Counter()
        registration = Counter()
        for i, k in proof:
            c = columns[i]
            left_right[c.left] -= k
            left_right[c.right] += k
            registration[pair_owner[c.left, c.right]] += k
        for i in sites:
            sites[i].append(left_right[i] % FIELD)
        for i in pairs:
            pairs[i].append(registration[i] % FIELD)
    return {"site": sites, "pair": pairs}


def prepare(target, profiles):
    active = [j for j, value in enumerate(target) if value or any(p[j] for p in profiles.values())]
    return active, tuple(target[j] for j in active), {i: tuple(p[j] for j in active) for i, p in profiles.items()}


def separator(target, corrections, prime=FIELD):
    """Return a constraint on target that annihilates each allowed correction."""
    pivots = {}
    for j, value in enumerate(target):
        terms = {k: profile[j] for k, profile in enumerate(corrections) if profile[j]}
        weights = {j: 1}
        for k, (pivot, trace, rhs) in sorted(pivots.items()):
            if k in terms:
                scale = terms[k]
                add_scaled(terms, pivot, -scale, prime)
                add_scaled(weights, trace, -scale, prime)
                value = (value - scale * rhs) % prime
        if terms:
            k = min(terms)
            scale = pow(terms[k], -1, prime)
            pivots[k] = ({i: c * scale % prime for i, c in terms.items()},
                         {i: c * scale % prime for i, c in weights.items()}, value * scale % prime)
        elif value:
            return sorted(weights.items()), value
    return None


def check_menu(target, profiles):
    active, observed, reduced = prepare(target, profiles)
    counts = []
    for size in (0, 1, 2):
        checked = compatible = 0
        digest = hashlib.sha256()
        first = None
        for choice in combinations(reduced, size):
            vectors = [reduced[i] for i in choice]
            proof = separator(observed, vectors)
            checked += 1
            if proof is None:
                compatible += 1
                continue
            weights, rhs = proof
            assert dot(weights, observed) == rhs != 0
            assert all(dot(weights, vector) == 0 for vector in vectors)
            record = [choice, [(active[i], w) for i, w in weights], rhs]
            digest.update((json.dumps(record, separators=(",", ":")) + "\n").encode())
            if first is None:
                first = record
        counts.append({"size": size, "checked": checked, "compatible": compatible,
                       "negative_sha256": digest.hexdigest(), "first_negative": first})
    return {"active_dependencies": len(active), "counts": counts}


def core_census(geometry, matrix, values):
    data = []
    for size in range(3):
        for dropped in combinations(range(1, 19), size):
            remaining = [i for i, c in enumerate(geometry.columns) if c.passage not in dropped]
            fit = system(matrix, values, remaining)
            data.append({"dropped": dropped, "rank": fit.rank, "conflict": fit.conflict})
    return data


def eye_census(geometry, matrix, witnesses, profiles):
    start = perf_counter()
    observed = [(geometry.sites[c.right].rank - geometry.sites[c.left].rank) % FIELD
                for c in geometry.columns]
    target = [dot(proof, observed) for proof in witnesses]
    scopes = core_census(geometry, matrix, observed)
    menus = {arm: check_menu(target, candidates) for arm, candidates in profiles.items()}
    path = write_json("robust_eyes.json", {"dependencies": witnesses, "menus": menus,
                      "core_census": scopes, "seconds": round(perf_counter() - start, 6)})
    print(path, {arm: [r["compatible"] for r in results["counts"]] for arm, results in menus.items()})
    print("compatible core removals", [r["dropped"] for r in scopes if r["conflict"] is None])


def actual_values(geometry, ranks):
    return [(ranks[c.right] - ranks[c.left]) % FIELD for c in geometry.columns]


def legal_site_edit(geometry, ranks):
    if set(ranks) != set(range(FIELD)):
        return False
    for panel, indices in geometry.panel_sites.items():
        tape = [geometry.frames[panel]] + [ranks[i] for i in indices]
        if tape[1] != 66 or any(a == b for a, b in zip(tape, tape[1:])):
            return False
    return True


def make_control(geometry, witnesses, profiles, arm, n, repeat):
    seed = 40120261500 + 10 * (arm == "pair") + 2 * n + repeat
    supplied = plant(geometry, "E", repeat, seed=seed)
    rng = random.Random(seed + 500)
    base = supplied["ranks"]
    options = list(profiles[arm])
    for draw in range(1, 129):
        perturb = sorted((i, rng.randrange(1, FIELD)) for i in rng.sample(options, n))
        ranks = base.copy()
        changes = {}
        for i, delta in perturb:
            if arm == "site":
                ranks[i] = (ranks[i] + delta) % FIELD
            else:
                c = geometry.columns[i]
                changes[c.left, c.right] = delta
        if not legal_site_edit(geometry, ranks):
            continue
        values = [(rhs + changes.get((c.left, c.right), 0)) % FIELD
                  for rhs, c in zip(actual_values(geometry, ranks), geometry.columns)]
        target = [dot(proof, values) for proof in witnesses]
        _, reduced, candidates = prepare(target, profiles[arm])
        if any(separator(reduced, [candidates[i] for i in choice]) is None
               for size in range(n) for choice in combinations(candidates, size)):
            continue
        assert separator(reduced, [candidates[i] for i, _ in perturb]) is None
        return {"arm": arm, "n": n, "repeat": repeat, "seed": seed, "draw": draw,
                "supplied": {k: supplied[k] for k in ("source", "ranks", "key")},
                "perturbations": perturb, "values": values, "ranks": ranks}
    raise RuntimeError(f"control {arm}/{n}/{repeat} exhausted the edit budget")


def exhaustive_tiny():
    prime = 3
    checked = 0
    for rows in ([{0: 1}] * 3, [{0: 1}, {1: 1}, {0: 1}, {1: 1}]):
        size = len(rows)
        constraints = dependencies(rows, prime)
        profiles = [[sum(weight for i, weight in proof if i == col) % prime
                     for proof in constraints] for col in range(size)]
        worlds = [tuple(sum(weight * key[j] for j, weight in r.items()) % prime for r in rows)
                  for key in product(range(prime), repeat=max(j for row in rows for j in row) + 1)]
        for rhs in product(range(prime), repeat=size):
            target = [dot(proof, rhs, prime) for proof in constraints]
            for k in range(3):
                for allowed in combinations(range(size), k):
                    brute = any(all(y == v or i in allowed for i, (y, v) in enumerate(zip(rhs, prediction)))
                                for prediction in worlds)
                    vectors = [profiles[i] for i in allowed]
                    proof = separator(target, vectors, prime)
                    assert brute == (proof is None)
                    if proof is not None:
                        weights, value = proof
                        assert dot(weights, target, prime) == value != 0
                        assert all(dot(weights, v, prime) == 0 for v in vectors)
                    checked += 1
    return checked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eyes"))
    args = parser.parse_args()
    start = perf_counter()
    geometry = load_geometry()
    _, _, matrix = design_matrix(geometry, "E")
    witnesses = dependencies(matrix)
    profiles = build_profiles(geometry.columns, witnesses)
    if args.stage == "eyes":
        eye_census(geometry, matrix, witnesses, profiles)
    else:
        tiny = exhaustive_tiny()
        controls = [make_control(geometry, witnesses, profiles, arm, n, r)
                    for arm in ("site", "pair") for n in range(3) for r in range(2)]
        path = write_json("robust_controls.json", {"controls": controls, "tiny_checks": tiny,
                          "seconds": round(perf_counter() - start, 6)})
        print(path, tiny, [r["draw"] for r in controls])


if __name__ == "__main__":
    main()
