"""Independent exact inclusion-exclusion for full palette use."""

from itertools import product
from math import comb, fsum, prod
import json
from pathlib import Path
import sys


LENGTHS = (74, 78, 93, 77, 112, 99, 94, 95, 89)
CLASS_SIZES = (41, 42)
UNSEEN = (29, 30)
RATES = (0.01, 0.1, 0.055, None)


def avoid(rank_set_sizes, rate):
    """Probability of avoiding a specified unseen subset in each panel."""
    by_length = {}
    if rate is None:
        # Without doubles, avoiding a set keeps its members permanently eligible.
        survival = (82 - sum(rank_set_sizes)) / 82
        return [survival ** length for length in LENGTHS]
    # Four states: (previous group, hidden topic), anchored in the upper group.
    current = [0.0, 0.0, 0.5, 0.5]
    matrix_columns = []
    for group, topic in product(range(2), repeat=2):
        column = []
        for previous, old_topic in product(range(2), repeat=2):
            weights = (3, 1) if topic == 0 else (1, 3)
            normalizer = sum(w * n for w, n in zip(weights, CLASS_SIZES)) - weights[previous]
            allowed = CLASS_SIZES[group] - (group == previous) - rank_set_sizes[group]
            column.append((rate if old_topic != topic else 1 - rate) * weights[group] * allowed / normalizer)
        matrix_columns.append(column)
    for length in range(1, max(LENGTHS) + 1):
        current = [sum(a * b for a, b in zip(column, current)) for column in matrix_columns]
        if length in LENGTHS:
            by_length[length] = sum(current)
    return [by_length[length] for length in LENGTHS]


def coverage_probabilities():
    terms = [[], [], [], [], []]
    for lower, upper in product(range(UNSEEN[0] + 1), range(UNSEEN[1] + 1)):
        observations = [avoid((lower, upper), q) for q in RATES]
        coefficient = (-1) ** (lower + upper) * comb(UNSEEN[0], lower) * comb(UNSEEN[1], upper)
        for k, values in enumerate(observations):
            terms[k].append(coefficient * prod(values))
        terms[4].append(coefficient * prod((low + high) / 2 for low, high in zip(*observations[:2])))
    return [fsum(row) for row in terms]


def main():
    audit_input, output = sys.argv[1:]
    rebuilt = coverage_probabilities()
    actual = [float(line.split()[1]) for line in Path(audit_input).read_text().splitlines()]
    assert len(actual) == 4
    error = max(abs(a - b) for a, b in zip(actual, rebuilt))
    assert error <= 1e-10, error
    names = ("slow", "fast", "fixed", "equal weight", "independent panel rates")
    payload = {
        "maximum_coverage_difference": error,
        "inclusion_exclusion": dict(zip(names, rebuilt)),
        "occupancy_dp": dict(zip(names, actual)),
        "shared_mixture": (rebuilt[0] + rebuilt[1]) / 2,
        "post_coverage_slow_weight": rebuilt[0] / (rebuilt[0] + rebuilt[1]),
        "subset_cells": (UNSEEN[0] + 1) * (UNSEEN[1] + 1),
    }
    Path(output).write_text(json.dumps(payload, indent=2) + "\n")


if __name__ == "__main__":
    main()
