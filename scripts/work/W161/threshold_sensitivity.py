"""Verify exact pass probabilities conditional on the enrolled W161 tracts."""

import math
import random
import time
from collections import defaultdict
from fractions import Fraction
from itertools import product

from design import RESULTS, TYPES, load, save, utc

OUTCOMES = ((0, 0), (1, 0), (1, 1))
DRAWS = 8192
LAWS = ("assigned", "uniform")


def pass_probability(arms, floors, gain_floor):
    gains = {0: Fraction(1)}
    for arm, floor in zip(arms, floors):
        counts = {(0, 0): Fraction(1)}
        for choices in arm:
            rolled = defaultdict(Fraction)
            for (prev_correct, prev_gain), amount in counts.items():
                for (correct, gain), probability in zip(OUTCOMES, choices):
                    if probability:
                        added = min(gain_floor, prev_gain + gain)
                        rolled[prev_correct + correct, added] += amount * probability
            counts = rolled
        passing = defaultdict(Fraction)
        for (correct, gain), probability in counts.items():
            if correct >= floor:
                passing[gain] += probability
        rolled_gains = defaultdict(Fraction)
        for previous, probability in gains.items():
            for additional, mass in passing.items():
                rolled_gains[min(gain_floor, previous + additional)] += probability * mass
        gains = rolled_gains
    return gains.get(gain_floor, Fraction(0)), sum(gains.values(), Fraction(0))


def brute(arms, floors, gain_floor):
    options = [(i, values) for i, arm in enumerate(arms) for values in arm]
    all_floors = enough_gain = Fraction(0)
    for chosen in product(range(3), repeat=len(options)):
        probability = Fraction(1)
        gains = 0
        correct = [0] * len(arms)
        for result, (i, chances) in zip(chosen, options):
            probability *= chances[result]
            use, new = OUTCOMES[result]
            correct[i] += use
            gains += new
        if all(n >= k for n, k in zip(correct, floors)):
            all_floors += probability
            if gains >= gain_floor:
                enough_gain += probability
    return enough_gain, all_floors


def category_rows(block, condition):
    result = []
    for kind in TYPES:
        arm = []
        for source in block["cases"]:
            both, c24 = [Fraction(*source["rates"][kind][stage][condition]) for stage in ("AB", "C24")]
            assert 0 <= both <= c24 <= 1
            arm.append((1 - c24, both, c24 - both))
        result.append(arm)
    return result


def simulate(arms, rng):
    edges = [[(float(miss), float(miss + both)) for miss, both, _ in arm] for arm in arms]
    tally = 0
    for _ in range(DRAWS):
        gain = 0
        passed = True
        for arm in edges:
            correct = 0
            for first, last in arm:
                sample = rng.random()
                correct += sample >= first
                gain += sample >= last
            passed &= correct >= 24
        tally += passed and gain >= 8
    return tally


def record_fraction(value):
    return {"rational": [value.numerator, value.denominator], "probability": float(value)}


def test_tiny(rng):
    for _ in range(24):
        arms = []
        for _ in TYPES:
            rows = []
            for _ in range(rng.randrange(1, 4)):
                a = rng.randrange(6)
                b = rng.randrange(6 - a)
                rows.append((Fraction(a, 5), Fraction(b, 5), Fraction(5 - a - b, 5)))
            arms.append(rows)
        floors = [rng.randrange(len(arm) + 1) for arm in arms]
        gain = rng.randrange(4)
        assert pass_probability(arms, floors, gain) == brute(arms, floors, gain)


def main():
    utc_begin, clock = utc(), time.perf_counter()
    rng = random.Random(1611201)
    test_tiny(random.Random(1611202))
    blocks = [load(RESULTS / f"census_{block}.json") for block in range(5)]
    results = {}
    for condition in LAWS:
        exact = []
        reports = []
        for block in blocks:
            arms = category_rows(block, condition)
            probability, floors_only = pass_probability(arms, (24, 24, 24), 8)
            correct = simulate(arms, rng)
            estimate = correct / DRAWS
            reports.append({
                "exact": record_fraction(probability), "all_rate_floors": record_fraction(floors_only),
                "simulation_successes": correct, "simulation_draws": DRAWS,
                "simulation_estimate": estimate,
                "simulation_standard_error": math.sqrt(estimate * (1 - estimate) / DRAWS),
            })
            exact.append(probability)
        combined = sum((math.prod(p if flag else 1 - p for p, flag in zip(exact[1:], tags))
                        for tags in product((False, True), repeat=4) if sum(tags) >= 3), Fraction(0))
        results[condition] = {"blocks": reports, "at_least_three_fresh_blocks_pass": record_fraction(combined)}
    out = {"conditional_laws": results, "tiny_brute_checks": 24, "start_utc": utc_begin, "end_utc": utc(),
           "seconds": time.perf_counter() - clock}
    save(RESULTS / "threshold_sensitivity.json", out)
    print({"exact": {condition: [round(row["exact"]["probability"], 4) for row in ans["blocks"]]
                     for condition, ans in results.items()},
           "replication": {condition: round(ans["at_least_three_fresh_blocks_pass"]["probability"], 4)
                           for condition, ans in results.items()}, "seconds": out["seconds"]})


if __name__ == "__main__":
    main()
