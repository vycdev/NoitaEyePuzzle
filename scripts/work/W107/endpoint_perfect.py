"""Sum the exact perfect-score endpoint mass by compatible row choices."""

import json
from fractions import Fraction
from itertools import combinations, product
from math import prod
from random import Random
from time import perf_counter

from exact_endpoint import CAP, candidate_rows, pair_tables, row_options
from replay import physical_inputs
from screen import OUT, write_receipt


def total_compatible(weights, compatible):
    """Keep only feasible choices for each remaining row, summing the final row."""
    initial = tuple(tuple(range(len(row))) for row in weights)
    examined = 0

    def count(survivors, depth):
        nonlocal examined
        if depth == len(weights) - 1:
            return sum(weights[depth][j] for j in survivors[0])
        weighted = 0
        for choice in survivors[0]:
            examined += 1
            if examined > CAP:
                raise OverflowError
            filtered = []
            for future, options in enumerate(survivors[1:], depth + 1):
                allowed = compatible[depth, future][choice]
                choices = tuple(j for j in options if allowed[j])
                if not choices:
                    break
                filtered.append(choices)
            else:
                weighted += weights[depth][choice] * count(filtered, depth + 1)
        return weighted

    return count(initial, 0), examined


def check_small():
    rng = Random(2026120310751)
    for _ in range(96):
        weights = [[rng.randrange(1, 5) for _ in range(rng.randrange(1, 5))]
                   for _ in range(rng.randrange(2, 6))]
        factors = {(i, j): [[rng.random() >= .25 for _ in weights[j]] for _ in weights[i]]
                   for i, j in combinations(range(len(weights)), 2)}
        brute = sum(prod(weights[i][choice] for i, choice in enumerate(assignment))
                    for assignment in product(*(range(len(row)) for row in weights))
                    if all(matrix[assignment[i]][assignment[j]] for (i, j), matrix in factors.items()))
        assert total_compatible(weights, factors)[0] == brute


def main():
    began = perf_counter()
    check_small()
    bodies, geometry = physical_inputs()
    rows = row_options(bodies, candidate_rows(bodies, geometry, 1, (6, 8, 10), False))
    denominator, pairwise = pair_tables(rows)
    compatible = {pair: [[value == needed for value in options] for options in table]
                  for pair, (needed, table) in pairwise.items()}
    weights = [[weight for weight, _ in row[-1]] for row in rows]
    original = json.loads((OUT / "extensions.json").read_text(encoding="utf-8"))["relaxed"]
    assert original["max_rate"] == "1"
    assert denominator == sum(c[1] for c in original["offsets"]["0"]["counts"])
    try:
        accepted, expanded = total_compatible(weights, compatible)
    except OverflowError:
        result = {"status": "UNKNOWN", "expanded": CAP}
    else:
        tail = Fraction(accepted, prod(sum(ws) for ws in weights))
        result = {
            "status": "EXACT", "expanded": expanded,
            "available_assignments": prod(map(len, weights)),
            "conditional_comparisons": denominator,
            "tail": [tail.numerator, tail.denominator, float(tail)],
            "monte_carlo_tail": original["tails"]["endpoint"]["p"],
        }
    result["small_weighted_controls"] = 96
    result["elapsed_seconds"] = perf_counter() - began
    write_receipt("endpoint_perfect.json", result)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
