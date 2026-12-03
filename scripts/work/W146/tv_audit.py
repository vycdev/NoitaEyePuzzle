"""Audit the marginal composition scale after exact no-double conditioning."""

import itertools
from fractions import Fraction

import numpy as np

import audit
import frequency as main


def time_marginals(probabilities, start):
    weights = main.continuation_weights(probabilities)
    k = weights.shape[1]
    incoming = np.eye(k)[start]
    output = []
    for row in weights:
        transition = np.tile(row, (k, 1))
        np.fill_diagonal(transition, 0)
        transition /= transition.sum(axis=1, keepdims=True)
        incoming = incoming @ transition
        output.append(incoming)
    return np.array(output)


def distance(first, second):
    return float(np.abs(first - second).sum() / 2)


def main_audit():
    weights = [Fraction(5, 12), Fraction(2, 12), Fraction(4, 12), Fraction(1, 12)]
    specs = [weights, weights[::-1], weights[::-1], weights]
    maximum = 0
    count = 0
    for start in range(4):
        laws = audit.exhaustive_word_law(specs, start)
        marginals = np.asarray([[float(sum(mass for word, mass in laws.items() if word[t] == k))
                                 for k in range(4)] for t in range(4)])
        predicted = time_marginals(np.asarray(specs, dtype=float), start)
        maximum = max(maximum, float(np.max(np.abs(marginals - predicted))))
        count += predicted.size
    assert maximum < 1e-12
    delta = .30 * main.K / (main.K - 1)
    first = np.r_[np.full(41, 1 + delta), np.full(41, 1 - delta), 1] / main.K
    second = np.r_[np.full(41, 1 - delta), np.full(41, 1 + delta), 1] / main.K
    assert abs(distance(first, second) - .30) < 1e-14
    sizes = [n - main.TRIM for n in main.LENGTHS]
    states = (0, 41, 82)
    averages = [{(start, n): time_marginals(np.tile(law, (n, 1)), start).mean(axis=0)
                 for n, start in itertools.product(sizes, states)} for law in (first, second)]
    between = [distance(averages[0][ls, a], averages[1][rs, b])
               for (a, b), (ls, rs) in itertools.product(itertools.permutations(sizes, 2),
                                                       itertools.product(states, repeat=2))]
    within = []
    for n, start, orientation in itertools.product(sizes, states, (0, 1)):
        banks = (first, second) if orientation == 0 else (second, first)
        split = n // 2
        p = np.vstack((np.tile(banks[0], (split, 1)), np.tile(banks[1], (n - split, 1))))
        marginals = time_marginals(p, start)
        within.append(distance(marginals[:split].mean(axis=0), marginals[split:].mean(axis=0)))
    main.write_json(main.RESULTS / "tv_audit.json", {
        "toy_marginal_cells": count, "max_toy_error": maximum, "nominal_proposal_tv": distance(first, second),
        "between_comparisons": len(between), "between_population_tv_min_max": [min(between), max(between)],
        "within_comparisons": len(within), "within_population_tv_min_max": [min(within), max(within)],
    })


if __name__ == "__main__":
    main_audit()
