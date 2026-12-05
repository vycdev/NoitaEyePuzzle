"""Independent Vandermonde and modular replay of W399's clock certificates."""

from __future__ import annotations

import json
import random
from collections import Counter
from functools import lru_cache
from itertools import product
from math import prod
from time import perf_counter

from scripts.work.W263 import replay as published
from scripts.work.W399 import clocks, screen as run
from scripts.work.W399.homophone_replay import orders, physical_windows


def design(words, degree, shared, modulus=83):
    seen = {}
    for side, word in enumerate(words):
        for c in word:
            seen.setdefault((0 if shared else side, c), len(seen))
    matrix = []
    for side, word in enumerate(words):
        for i, char in enumerate(word):
            chart = [0] * len(seen)
            chart[seen[(0 if shared else side, char)]] = 1
            clock = [pow(i, e, modulus) for e in range(degree + 1)]
            matrix.append(chart + ([0] * len(clock) + clock if side else clock + [0] * len(clock)))
    return matrix


def sparse_axpy(left, value, right, modulus):
    for slot, member in right.items():
        result = (left.get(slot, 0) - value * member) % modulus
        if result:
            left[slot] = result
        else:
            left.pop(slot, None)


@lru_cache(maxsize=None)
def vandermonde_relations(words, degree, shared, modulus=83):
    pivots = {}
    nullspace = []
    for ordinal, coefficients in enumerate(design(words, degree, shared, modulus)):
        observed = {ordinal: 1}
        row = {i: x for i, x in enumerate(coefficients) if x}
        while row:
            lead = min(row)
            if lead not in pivots:
                reciprocal = pow(row[lead], -1, modulus)
                pivots[lead] = ({i: x * reciprocal % modulus for i, x in row.items()},
                                {i: y * reciprocal % modulus for i, y in observed.items()})
                break
            prior, weights = pivots[lead]
            factor = row[lead]
            sparse_axpy(row, factor, prior, modulus)
            sparse_axpy(observed, factor, weights, modulus)
        else:
            nullspace.append(tuple(observed.items()))
    return tuple(nullspace)


def fails(relations, measured, modulus=83):
    return any(sum(coef * measured[i] for i, coef in dependency) % modulus for dependency in relations)


def check_certificate(weights, measured, words, shared, residue):
    matrix = design(words, 17, shared)
    if any(sum(coef * matrix[source][col] for source, coef in weights) % 83 for col in range(len(matrix[0]))):
        raise ValueError("An obstruction does not cancel the original Vandermonde variables")
    actual = sum(coef * measured[source] for source, coef in weights) % 83
    if actual == 0 or actual != residue:
        raise ValueError("Stored obstruction has no matching nonzero residue")


def teacher_basis(words, degree, shared, glyphs):
    selected = list(range(18)) + list(range(39, 57))
    matrix = design(words, degree, shared)
    observations = glyphs[0] + glyphs[1]
    pivots = {}
    for cell in selected:
        row = {col: value for col, value in enumerate(matrix[cell]) if value}
        rank = observations[cell]
        while row:
            col = min(row)
            factor = row[col]
            if col not in pivots:
                multiplier = pow(factor, -1, 83)
                pivots[col] = ({i: value * multiplier % 83 for i, value in row.items()}, rank * multiplier % 83)
                break
            before, previous = pivots[col]
            sparse_axpy(row, factor, before, 83)
            rank = (rank - factor * previous) % 83
        else:
            if rank:
                return None
    known = [{}, {}]
    for side in range(2):
        for i in range(18, 39):
            row = {col: value for col, value in enumerate(matrix[39 * side + i]) if value}
            answer = 0
            while row:
                col = min(row)
                if col not in pivots:
                    break
                before, previous = pivots[col]
                factor = row[col]
                sparse_axpy(row, factor, before, 83)
                answer = (answer + factor * previous) % 83
            else:
                known[side][i] = answer
    return known


def brute_oracle():
    checked = 0
    for p, words in ((3, ("ABA", "BAA")), (5, ("AB", "BAA"))):
        for shared, degree in product((False, True), (0, 1)):
            matrix = design(words, degree, shared, p)
            possible = {tuple(sum(a * b for a, b in zip(row, key)) % p for row in matrix)
                        for key in product(range(p), repeat=len(matrix[0]))}
            finite_difference = clocks.compile_system(*words, "shared" if shared else "independent", degree, modulus=p)
            rank = vandermonde_relations(words, degree, shared, p)
            for observations in product(range(p), repeat=len(matrix)):
                truth = observations in possible
                if truth == bool(clocks.obstruction(finite_difference, observations, p)) or truth == fails(rank, observations, p):
                    raise ValueError("Small-prime exact oracle disagrees")
                checked += 1
    interpolation = 0
    for p, degree in product((3, 5, 7), (0, 1, 2)):
        for coeffs in product(range(p), repeat=degree + 1):
            samples = [sum(a * pow(i, j, p) for j, a in enumerate(coeffs)) % p for i in range(p)]
            for i, expected in enumerate(samples):
                reconstructed = sum(a * b for a, b in zip(samples, clocks.lagrange_nodes(degree, i, p))) % p
                if reconstructed != expected:
                    raise ValueError("Small-prime interpolation oracle disagrees")
                interpolation += 1
    return checked, interpolation


def read_words(quotes):
    return {order: tuple(a + b for a, b in zip(heads, tails)) for order, (heads, tails) in orders(quotes).items()}


def replay_controls(path, source):
    cohorts = Counter()
    forecasts = Counter()
    mutations = 0
    perturbations = 0
    for case in json.loads(path.read_text(encoding="utf-8")):
        degree = case["degree"]
        shared = case["law"] == "shared"
        words = source[case["key"][2]]
        glyphs = case["glyphs"]
        for tape, word, coefficients, chart in zip(glyphs, words, case["clocks"], case["charts"]):
            if len(coefficients) != degree + 1 or coefficients[-1] == 0 or len(set(chart.values())) != len(chart):
                raise ValueError("Malformed synthetic clock or chart")
            physical = [(chart[char] + sum(c * pow(i, j, 83) for j, c in enumerate(coefficients))) % 83
                        for i, char in enumerate(word)]
            if physical != tape or any(a == b for a, b in zip(tape, tape[1:])):
                raise ValueError("Independent Horner-free clock replay disagrees")
        if fails(vandermonde_relations(words, degree, shared), glyphs[0] + glyphs[1]):
            raise ValueError("Vandermonde equations rejected a valid plant")
        truths = teacher_basis(words, degree, shared, glyphs)
        if truths is None or [{str(i): value for i, value in ranks.items()} for ranks in truths] != case["predictions"]:
            raise ValueError("Independent teacher predictions disagree")
        if degree >= 18:
            for tape in glyphs:
                perturbed = [(value + prod(i - anchor for anchor in range(18))) % 83 for i, value in enumerate(tape)]
                if perturbed[:18] != tape[:18] or any(a == b for a, b in zip(perturbed[18:], tape[18:])):
                    raise ValueError("Vanishing clock perturbation failed")
                perturbations += 21
        for side, i, rank in case["mutations"]:
            damaged = [row.copy() for row in glyphs]
            damaged[side][i] = rank
            if not fails(vandermonde_relations(words, degree, shared), damaged[0] + damaged[1]):
                raise ValueError("Vandermonde equations did not reject a forced forecast change")
            mutations += 1
        cohorts[degree] += 1
        forecasts[(degree, min(map(len, truths)))] += 1
    if dict(cohorts) != {1: 24, 2: 24, 4: 24, 8: 24, 18: 8, 24: 8, 38: 8}:
        raise ValueError("Missing clock control cohorts")
    return dict(cohorts), [[*key, count] for key, count in sorted(forecasts.items())], mutations, perturbations


def main():
    start = perf_counter()
    atlas, (bodies, trigrams) = published.load_atlas(), published.physical_bodies()
    positions, _ = physical_windows(atlas, bodies)
    receipt = json.loads((run.OUT / "CLOCKS.json").read_text(encoding="utf-8"))
    primary = json.loads((run.OUT / "PRIMARY.json").read_text(encoding="utf-8"))
    source = read_words(primary["quotes"])
    vectors = {key: tuple(bodies[panel][i] for line in coords for panel, i in line) for key, coords in positions.items()}
    if set(vectors) != {tuple(row["key"]) for row in receipt["rows"]}:
        raise ValueError("Wrong clock placement geometry")
    verified = 0
    for item in receipt["rows"]:
        key = tuple(item["key"])
        words, observed = source[key[2]], vectors[key]
        for name, result in item["laws"].items():
            if result["deg17_obstruction"] is None:
                raise ValueError("An eligible clock row is missing its rejection certificate")
            index, residue = result["deg17_obstruction"]
            weights = receipt["certificates"][f"{key[2]}/{name}"][str(index)]
            shared = name == "shared"
            check_certificate(weights, observed, words, shared, residue)
            level = result["least_linear_degree"]
            if fails(vandermonde_relations(words, level, shared), observed) or not fails(
                    vandermonde_relations(words, level - 1, shared), observed):
                raise ValueError("Independent minimum linear clock degree differs")
            verified += 1
    rng = random.Random(399225308)
    others = [label for label in range(83) if label != 66]
    for expected in receipt["nulls"]:
        substitution = dict(zip(others, rng.sample(others, len(others))))
        substitution[66] = 66
        if expected != [0, 0]:
            raise ValueError("Null contains an unhandled low-degree survivor")
        for key, actual in vectors.items():
            observed = tuple(substitution[value] for value in actual)
            for shared in (True, False):
                if not fails(vandermonde_relations(source[key[2]], 17, shared), observed):
                    raise ValueError("Independent relabeling null has an unhandled clock survivor")
    path = run.GENERATED / "clock_controls.json"
    if run.digest(path) != receipt["controls_checksum"]:
        raise ValueError("Generated clock control hash changed")
    cohorts, forecasts, mutations, perturbations = replay_controls(path, source)
    rank_cases, interpolation_cases = brute_oracle()
    result = {"physical_trigrams": trigrams, "certified_deg17_rejections_and_linear_floors": verified,
              "vindicated_relabeling_menus": len(receipt["nulls"]),
              "verified_small_field_constraint_cases": rank_cases, "verified_interpolation_cases": interpolation_cases,
              "plants_by_degree": cohorts, "minimum_forced_predictions": forecasts,
              "mutations_rejected": mutations, "vanishing_polynomial_checks": perturbations,
              "runtime_seconds": perf_counter() - start}
    run.write_json(run.OUT / "CLOCK_REPLAY.json", result)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
