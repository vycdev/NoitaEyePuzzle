"""Brute-force and out-of-family controls for the return scan."""

from collections import Counter
from itertools import combinations, permutations
from math import comb, fsum, sqrt

import numpy as np

from el1774_model import universal_no_double
from fm1577_common import decrypt, encrypt
from fs1883_geometry import forks as opening_forks
from fs1883_sources import rng
from nj1775_model import bank
from st1907_model import exhaustive, jumps, stencil_key
from st1907_score import Returns, SCALE


def roundtrip(text, glyphs, key):
    restored = decrypt(glyphs, *key)
    assert restored == text and encrypt(restored, *key) == glyphs


def verify_counts(statistic, glyphs):
    counts, opportunities = statistic.reference(glyphs)
    assert np.array_equal(statistic.opportunities, opportunities)
    assert np.array_equal(statistic.counts(glyphs), counts)


def brute_weights(statistic):
    """Enumerate all directed shapes and repeatedly propagate literal phase walks."""
    n = statistic.n
    templates = {}
    for a, b in permutations(range(1, n), 2):
        directed = jumps(n, (0, a, b))
        folded = tuple(sorted(min(j, n-j) for j in directed))
        templates.setdefault(folded, directed)
    assert sorted(templates) == statistic.shapes
    keys = statistic.shapes
    # Each vector evolves by shifts with coefficients n-3, 1, 1, 1.
    # A forward walk followed by its reverse gives the exact two-branch law.
    route = np.asarray([templates[key] for key in keys])
    probs = np.zeros((len(keys), n))
    probs[:, 0] = 1
    sites = np.arange(n)[None, :]
    rows = np.arange(len(keys))[:, None]
    for direction in (1, -1):
        neighbors = [(sites + direction * route[:, k, None]) % n for k in range(3)]
        for _ in range(statistic.ticks // 2):
            probs = ((n-3) * probs + sum(probs[rows, site] for site in neighbors)) / n
    selected = statistic.use.tolist()
    capacities = [int(statistic.opportunities[i]) for i in selected]
    weights = []
    for spectrum in probs:
        values = [float(spectrum[i]) for i in selected]
        mean = fsum(a*b for a, b in zip(values, capacities, strict=True)) / sum(capacities)
        centered = [x-mean for x in values]
        norm = sqrt(fsum(a*a*b for a, b in zip(centered, capacities, strict=True)))
        weights.append([round(SCALE * x/norm) for x in centered])
    result = np.asarray(weights, dtype=np.int64)
    assert np.array_equal(statistic.weights, result)
    return weights


def verify_score(statistic, glyphs, weights):
    counts, opportunities = statistic.reference(glyphs)
    assert np.array_equal(statistic.opportunities, opportunities)
    assert np.array_equal(statistic.counts(glyphs), counts)
    selected = [int(counts[i]) for i in statistic.use]
    assert statistic.score(counts) == max(
        sum(a*b for a, b in zip(selected, row, strict=True)) for row in weights)


def toy_l1249(n, k, generator):
    """Small analogue of the distinct even-defect L1249 control."""
    readers = bank("no-adjacent", generator.getrandbits(64), n=n, k=k)
    reset = generator.sample(range(n), n)
    identity = list(range(n))
    moves = [identity]
    three, four = 2 * comb(n, 3), 3 * comb(n, 4)
    for letter in range(1, k):
        while True:
            a, b, c, d = generator.sample(range(n), 4)
            row = identity.copy()
            pick = generator.randrange(1 + three + four)
            if 0 < pick <= three:
                row[a], row[b], row[c] = b, c, a
            elif pick > three:
                row[a], row[b], row[c], row[d] = b, a, d, c
            if row not in moves and universal_no_double(row, letter, readers):
                moves.append(row)
                break
    return reset, moves, readers


def separation(plants, controls):
    comparisons = Counter((a > b) - (a < b) for a in plants for b in controls)
    return (comparisons[1] + comparisons[0] / 2) / (len(plants) * len(controls))


def toy_report(check):
    phase = exhaustive()
    reports = {}
    for n in (23, 41):
        k = n // 3
        width = (101 * n // 83) + 9
        branches = min(k, 9)
        fork = [(i, j, 8) for i, j in combinations(range(branches), 2)]
        stat = Returns(n, [width]*branches, fork)
        weights = brute_weights(stat)
        plants, controls = [], []
        for case in range(80):
            check()
            generator = rng(f"st1907/v1/toys/{n}/{case}")
            alphabet = list(range(k))
            weights_by_letter = [1 / (i+2) for i in alphabet]
            start = generator.choices(alphabet, weights=weights_by_letter, k=8)
            text = [start+[letter]+generator.choices(alphabet, weights=weights_by_letter, k=width-9)
                    for letter in generator.sample(alphabet, branches)]
            for law, results in (("Stencil", plants), ("L1249", controls)):
                if law == "Stencil":
                    key, _ = stencil_key(generator, n, k)
                else:
                    key = toy_l1249(n, k, generator)
                glyphs = encrypt(text, *key)
                roundtrip(text, glyphs, key)
                assert opening_forks(glyphs) == fork
                if case < 10:
                    verify_score(stat, glyphs, weights)
                    rename = generator.sample(range(n), n)
                    renamed = [[rename[glyph] for glyph in row] for row in glyphs]
                    assert np.array_equal(stat.counts(glyphs), stat.counts(renamed))
                results.append(stat.score(stat.counts(glyphs)))
        reports[n] = dict(auc=separation(plants, controls), pairs=len(plants),
                          score_agreements=20, global_rename_checks=20,
                          shapes=len(stat.shapes), stencil_scores=plants, l1249_scores=controls)
    return dict(exhaustive_phase=phase, decks=reports)
