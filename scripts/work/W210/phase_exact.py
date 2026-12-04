"""Exact k=0 phase probabilities and independent tiny enumeration."""
from collections import Counter
from fractions import Fraction
from itertools import permutations
from math import comb, factorial

from model import RESULTS, put, utc
from phase import SHIFTS


def falling(n, r):
    assert 0 <= r <= n
    return factorial(n) // factorial(n - r)


def root_cycle_counts(n, readers):
    complement = n - readers
    all_permutations = falling(complement, readers) * factorial(complement)
    counts = [0] * (n + 1)
    for length in range(2, n + 1):
        for on_cycle in range(1, min(readers, length // 2) + 1):
            off_bank = length - on_cycle
            if off_bank > complement or complement - off_bank < readers - on_cycle:
                continue
            status_orders = comb(off_bank - 1, on_cycle - 1)
            rooted_cycles = (status_orders * falling(readers - 1, on_cycle - 1)
                            * falling(complement, off_bank))
            completions = (falling(complement - off_bank, readers - on_cycle)
                           * factorial(complement - off_bank))
            counts[length] += rooted_cycles * completions
    assert sum(counts) == all_permutations
    return all_permutations, counts


def tiny_exhaustive():
    legal = checks = 0
    for n in range(3, 9):
        for readers in range(1, n // 2 + 1):
            direct = Counter()
            for shuffle in permutations(range(n)):
                if any(shuffle[r] < readers for r in range(readers)):
                    continue
                slot = shuffle[0]
                length = 1
                while slot:
                    slot = shuffle[slot]
                    length += 1
                direct[length] += 1
                legal += 1
            total, counts = root_cycle_counts(n, readers)
            assert total == sum(direct.values())
            assert all(count == direct[length] for length, count in enumerate(counts))
            checks += 1
    return checks, legal


def main():
    checks, legal = tiny_exhaustive()
    total, lengths = root_cycle_counts(83, 27)
    probabilities = {}
    for shift in SHIFTS:
        count = sum(count for size, count in enumerate(lengths) if size and shift % size == 0)
        probability = Fraction(count, total)
        probabilities[shift] = {
            "probability_numerator": probability.numerator,
            "probability_denominator": probability.denominator,
            "expected_30_letter_rejoins": float(30 * probability),
        }
    put(RESULTS / "phase_exact.json", {
        "utc": utc(),
        "tiny_universe_checks": checks,
        "tiny_legal_permutations": legal,
        "predictions": probabilities,
    })
    print({shift: row["expected_30_letter_rejoins"] for shift, row in probabilities.items()})


if __name__ == "__main__":
    main()
