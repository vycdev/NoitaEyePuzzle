"""Exact localization bounds when both true side topologies are supplied."""

import json
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path

from quartet_screen import TreeBank, digest, protocol_digest, save, utc
from root_census import fraction_value


MENUS = ((50, 51, 52), (38, 47, 50, 51, 52, 55, 64), tuple(range(27, 76)))
RATES = (Fraction(1), Fraction(1, 4))


def pair_overlap_prior(bank):
    counts = defaultdict(Counter)
    for i, adjacent in enumerate(bank.moves):
        left = set(bank.signatures[i])
        overlap = [len(left & set(bank.signatures[j])) for j in adjacent
                   if bank.signatures[i] != bank.signatures[j]]
        assert overlap
        counts[len(overlap)].update(overlap)
    probabilities = Counter()
    for degree, row in counts.items():
        for shared, count in row.items():
            probabilities[shared] += Fraction(count, len(bank.trees) * degree)
    assert sum(probabilities.values()) == 1
    return probabilities


def feasible_interval_mass(menu, center, q):
    j = menu.index(center)
    r = 1 - q
    left = [r ** (center - earlier) for earlier in menu[:j + 1]]
    right = [r ** (later - center) for later in menu[j:]]
    lower = [a - b for a, b in zip(left, [0] + left)]
    upper = [a - b for a, b in zip(right, right[1:] + [0])]
    return {(i, j + k): a * b for i, a in enumerate(lower) for k, b in enumerate(upper) if a and b}


def check_small():
    menu = (1, 2, 4, 7)
    total = 0
    for q in (Fraction(0), Fraction(1, 4), Fraction(1, 2), Fraction(1)):
        for seam in menu:
            truth = Counter()
            for exclusive in product(range(2), repeat=8):
                left = max((i + 1 for i in range(seam) if exclusive[i]), default=0)
                right = min((i for i in range(seam, 8) if exclusive[i]), default=8)
                admitted = [i for i, cut in enumerate(menu) if left <= cut <= right]
                n = sum(exclusive)
                truth[min(admitted), max(admitted)] += q ** n * (1 - q) ** (8 - n)
                total += 1
            expected = feasible_interval_mass(menu, seam, q)
            assert {k: v for k, v in truth.items() if v} == expected
    return total


def probabilities_for_rate(menu, rate, prior):
    n = len(menu)
    nominal = menu.index(51)
    true = Counter()
    off = Counter()
    full_accuracy = Fraction()
    replayed_accuracy = Fraction()
    replayed_false = Fraction()
    for shared, weight in prior.items():
        q = rate * Fraction(15 - shared, 15)
        nonexclusive = 1 - q
        for cut in menu:
            entries = feasible_interval_mass(menu, cut, q)
            assert sum(entries.values()) == 1
            for (lo, hi), mass in entries.items():
                full_accuracy += weight * mass / (n * (hi - lo + 1))
                if lo <= nominal <= hi:
                    number_off = hi - lo
                    if cut == 51:
                        true[number_off] += weight * mass
                    else:
                        off[number_off] += weight * mass / (n - 1)
        # A fixed mask of exclusive sites partitions the cuts into contiguous classes.
        # The best uniform-prior guess wins once per class.
        expected_classes = 1 + sum(1 - nonexclusive ** (b - a) for a, b in zip(menu, menu[1:]))
        replayed_accuracy += weight * expected_classes / n
        replayed_false += weight * sum(nonexclusive ** abs(cut - 51) for cut in menu if cut != 51) / (n - 1)

    assert full_accuracy == replayed_accuracy
    assert sum(true.values()) == 1 and sum(off.values()) == replayed_false
    assert all(off[k] == true[k] * k / (n - 1) for k in range(n))

    # Feasible intervals with fewer off-seam alternatives have larger likelihood ratios.
    sensitivity_remaining = Fraction(3, 4)
    optimal_far = Fraction()
    for k in range(n):
        take = min(sensitivity_remaining, true[k])
        optimal_far += take * k / (n - 1)
        sensitivity_remaining -= take
    assert not sensitivity_remaining
    return dict(best_exact_uniform_cut_accuracy=fraction_value(full_accuracy),
                on_seam_unique_at_truth=fraction_value(true[0]),
                min_off_at_75pct_on=fraction_value(optimal_far),
                min_off_at_100pct_on=fraction_value(replayed_false))


def main():
    started = utc()
    clock = time.perf_counter()
    prior = pair_overlap_prior(TreeBank())
    toy = check_small()
    conditions = {}
    for rate in RATES:
        conditions[str(rate)] = {len(menu): probabilities_for_rate(menu, rate, prior) for menu in MENUS}
    result = dict(started_utc=started, ended_utc=utc(), wall_seconds=time.perf_counter() - clock,
                  protocol_sha256=protocol_digest("Follow-up 6 — Bound exact seam localization with supplied trees"),
                  script_sha256=digest(Path(__file__)), menus=MENUS, toy_cases=toy,
                  shared_splits_prior={k: fraction_value(v) for k, v in sorted(prior.items())},
                  conditions=conditions)
    save("seam_resolution.json", result)
    print(json.dumps({rate: {n: {key: v["decimal"] for key, v in data.items()} for n, data in menus.items()}
                      for rate, menus in conditions.items()}, indent=2))


if __name__ == "__main__":
    main()
