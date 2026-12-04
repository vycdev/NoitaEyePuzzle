"""Eliminate polynomial additive clocks using the two copies of LAULETAHAN."""

from collections import Counter
from itertools import product
import json
from math import comb
from random import Random
from time import perf_counter

import replay

MOD = 83
WIDTH = 41
DEGREE = 10
OFFSET = 11
GAP = 10
SEED = 2990010


def newton_coefficients(y):
    row = list(y)
    terms = []
    while row:
        terms.append(row[0])
        row = [(b - a) % MOD for a, b in zip(row, row[1:])]
    return terms


def standard_difference(newton):
    size = len(newton)
    standard = [0] * size
    basis = [1]
    for k, value in enumerate(newton):
        for i, coefficient in enumerate(basis):
            standard[i] = (standard[i] + value * coefficient) % MOD
        if k + 1 == size:
            break
        shifted = [0] + basis
        for i, coefficient in enumerate(basis):
            shifted[i] = (shifted[i] - k * coefficient) % MOD
        basis = [number * pow(k + 1, -1, MOD) % MOD for number in shifted]
    return standard


def reverse_difference(standard):
    residue = standard.copy()
    phase = [0] * (len(residue) + 1)
    for k in range(len(residue), 0, -1):
        phase[k] = residue[k - 1] * pow(GAP * k % MOD, -1, MOD) % MOD
        for i in range(k):
            residue[i] = (residue[i] - phase[k] * comb(k, i) * pow(GAP, k - i, MOD)) % MOD
    assert not any(residue)
    return phase


def poly_value(coefficients, x):
    result = 0
    for a in reversed(coefficients):
        result = (result * x + a) % MOD
    return result


def repeated_pairs(word):
    return tuple((word.index(letter), i) for i, letter in enumerate(word) if word.index(letter) != i)


def difference_rows(pairs):
    return [tuple((pow(j, k, MOD) - pow(i, k, MOD)) % MOD for k in range(1, DEGREE + 1))
            for i, j in pairs]


def gaussian(rows, target):
    table = [list(row) + [y] for row, y in zip(rows, target)]
    for col in range(DEGREE):
        pivot = next(r for r in range(col, len(table)) if table[r][col])
        table[col], table[pivot] = table[pivot], table[col]
        v = table[col]
        inverse = pow(v[col], -1, MOD)
        table[col] = v = [(x * inverse) % MOD for x in v]
        for r, old in enumerate(table):
            if r != col and old[col]:
                multiplier = old[col]
                table[r] = [(x - multiplier * y) % MOD for x, y in zip(old, v)]
    if any(row[-1] for row in table[DEGREE:]):
        return None
    return [0] + [row[-1] for row in table[:DEGREE]]


def first_incompatibility(word, expected, actual):
    for i, j in repeated_pairs(word):
        if actual[j] != actual[i]:
            return (i, j, "repeat", (expected[j] - expected[i]) % MOD, (actual[j] - actual[i]) % MOD)
    for j in range(len(word)):
        for i in range(j):
            if word[j] != word[i] and actual[j] == actual[i]:
                return (i, j, "collision", (expected[j] - expected[i]) % MOD, 0)
    return None


REPEAT_VERB = tuple((OFFSET + i, OFFSET + GAP + i) for i in range(GAP))
REPEAT_ROWS = difference_rows(REPEAT_VERB)


def examine(raw, words, full_equations):
    delta = [(raw[j] - raw[i]) % MOD for i, j in REPEAT_VERB]
    newton = newton_coefficients(delta)
    degree = max((i + 1 for i, a in enumerate(newton) if a), default=0)
    phase = reverse_difference(standard_difference(newton))
    assert degree == max((i for i, a in enumerate(phase) if a), default=0)
    adjustment = [poly_value(phase, t - OFFSET) for t in range(WIDTH)]
    for (i, j), diff in zip(REPEAT_VERB, delta):
        assert (adjustment[j] - adjustment[i]) % MOD == diff
    residual = tuple((glyph - p) % MOD for glyph, p in zip(raw, adjustment))

    independent = gaussian(REPEAT_ROWS, delta)
    independent_adjustment = [sum(a * pow(t, k, MOD) for k, a in enumerate(independent)) % MOD
                              for t in range(WIDTH)]
    assert [((x - adjustment[0]) % MOD) for x in adjustment] == independent_adjustment
    assert degree == max((i for i, a in enumerate(independent) if a), default=0)

    outcome = {}
    for spelling, word in words.items():
        obstruction = first_incompatibility(word, adjustment, residual)
        pairs, rows = full_equations[spelling]
        relations = [(raw[j] - raw[i]) % MOD for i, j in pairs]
        full = gaussian(rows, relations)
        if full is None:
            assert obstruction is not None and obstruction[2] == "repeat"
        else:
            assert full == independent
            corrected = tuple((glyph - f) % MOD for glyph, f in zip(raw, independent_adjustment))
            assert (obstruction is None) == (replay.kernel(corrected) == replay.kernel(word))
        outcome[spelling] = obstruction
    return degree, outcome


def source_data():
    heads, tails = replay.original_words()
    words = {s: h["A"] + tails["A"] for s, h in heads.items()}
    for word in words.values():
        assert len(word) == WIDTH
        assert word[OFFSET:OFFSET + 2 * GAP] == "LAULETAHAN" * 2
    equations = {spelling: (repeated_pairs(word), difference_rows(repeated_pairs(word)))
                 for spelling, word in words.items()}
    return words, equations


def controls(words, equations):
    rng = Random(SEED)
    results = []
    checked_cells = 0
    for degree, repeat in product((0, 1, 2, 4, 7, 10), range(4)):
        spelling = replay.SPELLINGS[repeat % 2]
        source = words[spelling]
        alphabet = sorted(set(source))
        chart = dict(zip(alphabet, rng.sample(range(MOD), len(alphabet))))
        coefficients = [rng.randrange(MOD) for _ in range(degree)] + [rng.randrange(1, MOD)]
        if degree == 0:
            coefficients[0] = rng.randrange(MOD)
        start = rng.randrange(24, 73)
        glyphs = [(chart[c] + sum(a * pow(t, k, MOD) for k, a in enumerate(coefficients))) % MOD
                  for t, c in enumerate(source, start)]
        predicted, outcome = examine(glyphs, words, equations)
        assert predicted == degree and outcome[spelling] is None
        physical = replay.reverse_build({"plant": [0] * start + glyphs})["plant"]
        for t, c in enumerate(source, start):
            glyph = replay.read_observed(physical[t + 1])
            assert (glyph - poly_value(coefficients, t)) % MOD == chart[c]
            checked_cells += 1
        mutated = glyphs.copy()
        mutated[OFFSET + GAP] = (mutated[OFFSET + GAP] + 1) % MOD
        wrong_degree, wrong = examine(mutated, words, equations)
        results.append({"spelling": spelling, "degree": degree, "minimum_degree": predicted,
                        "mutant_minimum_degree": wrong_degree,
                        "mutant_compatible": {s: failure is None for s, failure in wrong.items()}})
    return {"seed": SEED, "cases": results, "supplied_physical_cells": checked_cells}


def all_starts(atlas, bodies):
    enrolled = {(panel, begin + offset) for legs in atlas.values() for panel, begin, _ in legs
                for offset in (0, 4) if begin + offset + WIDTH <= len(bodies[panel])}
    return enrolled, [(panel, begin) for panel, body in bodies.items() for begin in range(len(body) - WIDTH + 1)]


def eye_scan(words, equations):
    atlas, bodies, frames = replay.physical.load_frames()
    enrolled, starts = all_starts(atlas, bodies)
    degrees, original_degrees, outcomes = Counter(), Counter(), Counter()
    details = []
    for panel, start in starts:
        raw = bodies[panel][start:start + WIDTH]
        physical_read = tuple(replay.read_observed(x) for x in frames[panel][start + 1:start + 1 + WIDTH])
        assert raw == physical_read
        degree, obstruction = examine(raw, words, equations)
        degrees[degree] += 1
        if (panel, start) in enrolled:
            original_degrees[degree] += 1
        for spelling, conflict in obstruction.items():
            kind = conflict[2] if conflict else "exact"
            outcomes[spelling, kind] += 1
            if conflict:
                i, j, _, expected, residual = conflict
                assert (physical_read[j] - physical_read[i] - expected) % MOD == residual
        details.append((panel, start, degree, obstruction))
    return {"all_starts": len(starts), "original_distinct_A_starts": len(enrolled),
            "minimum_degrees": degrees, "original_minimum_degrees": original_degrees,
            "outcomes": {s: {k: v for (spelling, k), v in outcomes.items() if spelling == s} for s in words},
            "physical_cells_replayed": len(starts) * WIDTH, "details": details}


def main():
    started = perf_counter()
    words, equations = source_data()
    supplied = controls(words, equations)
    target = eye_scan(words, equations)
    result = {"controls": supplied, "eyes": target, "wall_seconds": perf_counter() - started}
    (replay.OUT / "repeat_phase.json").write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n")
    summary = {k: v for k, v in target.items() if k != "details"}
    print(dict(summary, seconds=result["wall_seconds"],
               mutant_exact=sum(any(case["mutant_compatible"].values()) for case in supplied["cases"])))


if __name__ == "__main__":
    main()
