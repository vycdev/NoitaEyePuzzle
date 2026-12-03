"""Independent moments for W084's exact opening probability."""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb, factorial, prod

import occupancy
import slots


def multiplicities():
    canonical = set()
    for draw in product(range(4), repeat=4):
        renaming = {}
        canonical.add(tuple(renaming.setdefault(x, len(renaming)) for x in draw))
    return Counter(tuple(sorted(Counter(ids).values())) for ids in canonical)


def moment_count(weights):
    # For 9 bodies there can be at most three categories of size at least 3.
    # I(R>=2) = choose(R,2) - 2 choose(R,3).
    level2 = 0
    for first, second in combinations(weights, 2):
        other = 64 - first - second
        for a in range(3, 7):
            for b in range(3, 10 - a):
                level2 += comb(9, a) * comb(9 - a, b) * first ** a * second ** b * other ** (9 - a - b)
    level3 = sum((a * b * c) ** 3 for a, b, c in combinations(weights, 3))
    return level2 - 2 * factorial(9) // factorial(3) ** 3 * level3


def main():
    partitions = multiplicities()
    laws = []
    for width in (3, 5, 11):
        choices = 83 * 82 ** (width - 1)
        law = {sizes: Fraction(partitions[sizes] * factorial(len(sizes)) * comb(choices, len(sizes)),
                               choices ** 4)
               for sizes in partitions}
        assert sum(law.values()) == 1
        laws.append(law)

    # Combine bank laws by the multiset of final category weights.
    weights_law = Counter()
    for x, y, z in product(*laws):
        weights = tuple(sorted(a * b * c for a, b, c in product(x, y, z)))
        weights_law[weights] += laws[0][x] * laws[1][y] * laws[2][z]

    moment_probability = sum(p * Fraction(moment_count(w), 64 ** 9) for w, p in weights_law.items())
    dp_probability, union = occupancy.opening_probability()
    assert moment_probability == dp_probability <= union
    out = {"distinct_category_weight_patterns": len(weights_law),
           "bank_pattern_combinations": prod(map(len, laws)),
           "exact_opening": occupancy.exact_record(moment_probability)}
    slots.save_json(slots.RESULTS / "occupancy_replay.json", out)
    print(out)


if __name__ == "__main__":
    main()
