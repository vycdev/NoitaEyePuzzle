"""Compute and validate two-panel power under unassisted alias emission."""

import random
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import prod, sqrt
from time import perf_counter

from scripts.work.W143 import fork_sweep as sweep, plants, replay, screen


SEED = 202612031435
PACKETS = 256
NULL_SUBSET = 8
LOWER_TRAIN = (3,)
ARMS = ("pooled", "W2_only")
OUTPUT = screen.RESULTS / "alias_power.json"


def occupancy(draws):
    states = Counter({0: 1})
    for _ in range(draws):
        updated = Counter()
        for used, count in states.items():
            if used:
                updated[used] += count * used
            if used < 3:
                updated[used + 1] += count * (3 - used)
        states = updated
    return states


def trained_count_distributions(subject, shared, start, arm):
    for letter in shared:
        sites = [start + index for index, value in enumerate(subject) if value == letter]
        if arm == "pooled" and 24 in sites:
            yield [(3, Fraction(1))]
            continue
        draws = len(sites) if arm == "W2_only" else sum(2 if site < 24 else 4 for site in sites)
        yield [(count, Fraction(ways, 3 ** draws)) for count, ways in occupancy(draws).items()]


def positive_strings(word_counts, trained):
    distribution = [1]
    for letter, multiplicity in word_counts.items():
        all_options = 3 ** multiplicity
        unseen = (3 - trained.get(letter, 0)) ** multiplicity
        extended = [0] * (len(distribution) + 1)
        for covered, ways in enumerate(distribution):
            extended[covered] += ways * unseen
            extended[covered + 1] += ways * (all_options - unseen)
        distribution = extended
    return sum(distribution[screen.MIN_PREDICTED:])


@lru_cache(maxsize=None)
def enumerated_signatures(word, shared):
    positions = [tuple(i for i, value in enumerate(word) if value == letter) for letter in shared]
    signatures = Counter()
    for emission in product(range(3), repeat=len(word)):
        signature = tuple(min(emission[i] for i in indices) for indices in positions)
        signatures[signature] += 1
    return signatures


def two_distinct(total, qualifying):
    unqualified = total - qualifying
    none = unqualified ** 5
    exactly_one_kind = qualifying * ((unqualified + 1) ** 5 - none)
    return Fraction(total ** 5 - none - exactly_one_kind, total ** 5)


def expected_power(pair, start, arm):
    subject, word = pair
    shared = tuple(sorted(set(subject) & set(word)))
    signature_counts = enumerated_signatures(word, shared)
    assert sum(signature_counts.values()) == 3 ** len(word)
    probability = Fraction(0)
    minimum_counts = trained_count_distributions(subject, shared, start, arm)
    for state in product(*minimum_counts):
        known, probabilities = zip(*state)
        expected = positive_strings(Counter(word), dict(zip(shared, known)))
        explicit = sum(
            ways for signature, ways in signature_counts.items()
            if sum(alias < count for alias, count in zip(signature, known)) >= screen.MIN_PREDICTED
        )
        assert expected == explicit
        probability += prod(probabilities) * two_distinct(3 ** len(word), expected)
    return probability


def mathematical_controls():
    for draws in range(9):
        explicit = Counter(len(set(emission)) for emission in product(range(3), repeat=draws))
        assert occupancy(draws) == explicit
    for total in range(1, 7):
        for qualifying in range(total + 1):
            count = sum(
                len({glyph for glyph in emission if glyph < qualifying}) >= 2
                for emission in product(range(total), repeat=5)
            )
            assert two_distinct(total, qualifying) == Fraction(count, total ** 5)


def prepared_cases(bodies, start, train):
    return [screen.prepare(bodies, subject, len(word), 3, start, start + sweep.SEPARATION, train)
            for subject, word in screen.PAIRS]


def score(bodies, pairs, prepared, start):
    return max(screen.grade(bodies, subject, word, 3, case, start, start + sweep.SEPARATION)["score"]
               for (subject, word), case in zip(pairs, prepared))


def sampled_tails(bodies, start):
    prepared = {
        name: prepared_cases(bodies, start, train)
        for name, train in zip(ARMS, (screen.TRAIN, LOWER_TRAIN))
    }
    observed = {arm: score(bodies, screen.PAIRS, cases, start) for arm, cases in prepared.items()}
    hits = Counter()
    for pairs in screen.null_pairs():
        for arm, cases in prepared.items():
            hits[arm] += score(bodies, pairs, cases, start) >= observed[arm]
    return {arm: {"score": observed[arm], "p": (1 + hits[arm]) / (1 + screen.DRAWS)}
            for arm in ARMS}


def main():
    clock = perf_counter()
    mathematical_controls()
    rng = random.Random(SEED)
    receipts = []
    for start in sweep.STARTS:
        end = start + sweep.SEPARATION
        for index, pair in enumerate(screen.PAIRS):
            subject, word = pair
            exact = {arm: expected_power(pair, start, arm) for arm in ARMS}
            totals, sampled = Counter(), []
            for trial in range(PACKETS):
                chart = plants.chart_draw(rng)
                bodies, text = plants.positive(pair, chart, rng, guided=False, subject_start=start,
                                               confirmer_start=end)
                if trial == 0:
                    physical = plants.audited_bodies(bodies, text, chart, confirmer_start=end)
                for arm, train in zip(ARMS, (screen.TRAIN, LOWER_TRAIN)):
                    state = screen.prepare(bodies, subject, len(word), 3, start, end, train)
                    result = screen.grade(bodies, subject, word, 3, state, start, end)
                    totals[arm] += result["score"] >= 2
                    if trial == 0:
                        reference = replay.examine(physical, subject, len(word), 3, start, end, train)
                        assert result == replay.grade(physical, subject, word, 3, reference, start, end)
                if start == screen.SUBJECT and trial < NULL_SUBSET:
                    sampled.append(sampled_tails(bodies, start))
            arms = {}
            for arm, rational in exact.items():
                p = float(rational)
                delta = totals[arm] - PACKETS * p
                assert abs(delta) <= 4 * sqrt(PACKETS * p * (1 - p)) + 1, (start, pair, arm, delta)
                arms[arm] = {
                    "theory": p,
                    "theory_fraction": str(rational),
                    "two_panel_successes": totals[arm],
                    "monte_carlo": totals[arm] / PACKETS,
                }
            receipts.append({"start": start, "pair": index + 1, "arms": arms,
                             "primary_null_subset": sampled})
            print(f"Start {start}, pair {index + 1}: {dict(totals)} of {PACKETS}", flush=True)
    screen.write_json(OUTPUT, {"seed": SEED, "packets_per_cell": PACKETS, "cells": receipts,
                               "seconds": perf_counter() - clock})


if __name__ == "__main__":
    main()
