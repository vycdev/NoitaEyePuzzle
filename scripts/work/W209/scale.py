"""Transfer at original glyph rarity with increasing independent exposure."""

import bisect
import itertools
import json
import math
import time
from collections import Counter
from fractions import Fraction

import power
import replay
import screen


Q = 1 / 82
STRENGTHS = (.65, 1)
SCALES = (1, 4, 16, 64)
CASES = 512
LIMIT = 1200


def build_laws(case, eta_index):
    source = screen.rng(90 + eta_index, case)
    target = source.choice(screen.LABELS), source.randrange(3)
    center, coord = target
    digits = source.sample(range(4), 2)
    ordinary = [x for x in screen.LABELS if x != center]
    arms = [screen.ARMS[x][coord] for x in ordinary]
    banks = [[x for x in ordinary if x // 25 == d] for d in digits]
    stable = dict(zip(ordinary, arms))
    eta = STRENGTHS[eta_index]
    stable_initial = power.cumulative_stationary(ordinary, stable, banks, Q, eta)
    held = []
    for _ in range(3):
        swapped = arms.copy()
        source.shuffle(swapped)
        switched = dict(zip(ordinary, swapped))
        held.append((switched, power.cumulative_stationary(ordinary, switched, banks, Q, eta)))
    return source, target, ordinary, banks, stable, stable_initial, held


def add_rows(word, center, body, rows, copy_number):
    for index in screen.CENTERS[body]:
        predecessor, focal, successor = word[index - 1:index + 2]
        rows.append((body, index + copy_number * 200,
                     center if predecessor >= 83 else predecessor,
                     center if focal >= 83 else focal,
                     center if successor >= 83 else successor))


def nominations(rows):
    groups = [[] for _ in screen.LABELS]
    for panel, _, pred, glyph, successor in rows:
        groups[glyph].append((panel, pred, successor // 25))
    candidates = []
    for glyph, items in enumerate(groups):
        if sum(panel < screen.TRAIN for panel, _, _ in items) < 6:
            continue
        for dim in range(3):
            by_body = [[[0] * 5 for _ in range(2)] for _ in screen.PANELS]
            training = [[0] * 5 for _ in range(2)]
            for panel, pred, successor in items:
                arm = screen.ARMS[pred][dim]
                by_body[panel][arm][successor] += 1
                if panel < screen.TRAIN:
                    training[arm][successor] += 1
            if min(map(sum, training)) >= 3:
                gain = math.fsum(screen.out_of_body(by_body, training))
                candidates.append((gain, (glyph, dim), by_body, training))
    if not candidates:
        return None
    maximum = max(candidate[0] for candidate in candidates)
    return next(candidate for candidate in candidates if candidate[0] >= maximum - screen.TOL)


def allocations(columns, count):
    if not columns:
        if count == 0:
            yield ()
        return
    available = sum(columns[1:])
    for first in range(max(0, count - available), min(count, columns[0]) + 1):
        for remainder in allocations(columns[1:], count - first):
            yield (first, *remainder)


def forecasts(training):
    total = sum(map(sum, training))
    return [[Fraction((training[r][d] + 1) * (total + 5),
                      (sum(training[r]) + 5) * (training[0][d] + training[1][d] + 1))
             for d in range(5)] for r in range(2)]


def ratio(predictions, panel):
    return math.prod(ratio_ ** n for gains, counts in zip(predictions, panel) for ratio_, n in zip(gains, counts))


def panel_distribution(panel, predictions):
    columns = tuple(a + b for a, b in zip(*panel))
    denominator = math.comb(sum(columns), sum(panel[0]))
    distribution = Counter()
    for upper in allocations(columns, sum(panel[0])):
        lower = tuple(total - a for total, a in zip(columns, upper))
        weight = math.prod(math.comb(total, a) for total, a in zip(columns, upper))
        distribution[ratio(predictions, (upper, lower))] += weight
    assert sum(distribution.values()) == denominator
    return distribution


def inclusive_tail(training, held):
    predictions = forecasts(training)
    observed = math.prod(ratio(predictions, group) for group in held)
    a, b, c = sorted((panel_distribution(counts, predictions) for counts in held), key=len)
    support = sorted(c)
    prefix = list(itertools.accumulate((c[x] for x in support), initial=0))
    hits = 0
    for first, weight_1 in a.items():
        for second, weight_2 in b.items():
            idx = bisect.bisect_left(support, observed / (first * second))
            hits += weight_1 * weight_2 * (prefix[-1] - prefix[idx])
    return hits, sum(a.values()) * sum(b.values()) * sum(c.values())


def evaluate(rows, target, is_control, audit):
    candidate = nominations(rows)
    empty = {"accurate": False, "tight_rep": False, "relaxed_rep": False,
             "tight": False, "relaxed": False, "hits": None, "mass": None}
    if candidate is None:
        if audit:
            independent = replay.catalog(rows, replay.group_rows(rows))
            assert not independent
        return empty, 0
    train_gain, choice, fits, training = candidate
    held = fits[6:]
    held_gains = [screen.gain(counts, training) for counts in held]
    tight = sum(all(map(sum, counts)) and value > screen.TOL for counts, value in zip(held, held_gains)) >= 2
    both_arms = all(sum(sum(counts[r]) for counts in held) for r in range(2))
    relaxed = both_arms and sum(value > screen.TOL for value in held_gains) >= 2
    hits, mass = inclusive_tail(training, held) if relaxed else (None, None)
    flagged = relaxed and 20 * hits <= mass and (is_control or choice == target)
    checked = 0
    if audit:
        independent = replay.catalog(rows, replay.group_rows(rows))
        chosen, _, strict, details = replay.replay_score(independent, [site[-1] for site in rows], detail=True)
        assert chosen == list(choice) and strict == tight
        assert abs(replay.log_ratio(details["training"]) - train_gain) < screen.TOL
        assert details["by_body"] == fits and details["training_counts"] == training
        if relaxed:
            # Independently build weighted products and convolve the first two
            # panels, then use sorted order for the third.
            weights = []
            observed_ratio = math.prod(details["holds"])
            for counts in held:
                n0 = sum(counts[0])
                pooled = [a + b for a, b in zip(*counts)]
                table = Counter()
                for upper in itertools.product(*(range(c + 1) for c in pooled)):
                    if sum(upper) == n0:
                        assigned = [upper, [c - x for c, x in zip(pooled, upper)]]
                        outcome = Counter({(r, d): x for r, group in enumerate(assigned) for d, x in enumerate(group)})
                        fixed = Counter({(r, d): x for r, group in enumerate(training) for d, x in enumerate(group)})
                        value = replay.ratio(outcome, fixed, list(map(sum, training)))
                        table[value] += math.prod(math.comb(c, x) for c, x in zip(pooled, upper))
                weights.append(table)
            maximum = sorted(weights[2], reverse=True)
            accumulated = list(itertools.accumulate(weights[2][v] for v in maximum))
            exact = 0
            for r0, w0 in weights[0].items():
                for r1, w1 in weights[1].items():
                    lo, hi = 0, len(maximum)
                    while lo < hi:
                        mid = (lo + hi) // 2
                        if r0 * r1 * maximum[mid] >= observed_ratio:
                            lo = mid + 1
                        else:
                            hi = mid
                    if lo:
                        exact += w0 * w1 * accumulated[lo - 1]
            assert exact == hits and math.prod(sum(w.values()) for w in weights) == mass
            checked = 1
    return {
        "accurate": choice == target, "tight_rep": tight, "relaxed_rep": relaxed,
        "tight": flagged and tight, "relaxed": flagged, "hits": hits, "mass": mass,
    }, checked


def exact_small():
    source = screen.rng(92)
    examined = 0
    for length in range(1, 10):
        for n0 in range(length + 1):
            outcomes = [source.randrange(4) for _ in range(length)]
            start = [Counter(outcomes[:n0]), Counter(outcomes[n0:])]
            panel = [[counts[d] for d in range(5)] for counts in start]
            training = [[source.randrange(5) for _ in range(5)] for _ in range(2)]
            predictions = forecasts(training)
            oracle = Counter()
            for indices in itertools.combinations(range(length), n0):
                group = set(indices)
                odds = math.prod(predictions[int(i not in group)][digit] for i, digit in enumerate(outcomes))
                oracle[odds] += 1
                examined += 1
            assert panel_distribution(panel, predictions) == oracle
    return examined


def report(journal):
    cells = []
    for eta in STRENGTHS:
        for replica in SCALES:
            cohort = [case for case in journal if case["eta"] == eta and case["replicates"] == replica]
            n = len(cohort)
            entry = {"eta": eta, "replicates": replica, "completed": n}
            for group in ("stable", "switched"):
                successes = {rule: sum(row[group][rule] for row in cohort) for rule in ("tight", "relaxed")}
                entry[group] = {
                    "accurate": sum(row[group]["accurate"] for row in cohort),
                    "tight_rep": sum(row[group]["tight_rep"] for row in cohort),
                    "relaxed_rep": sum(row[group]["relaxed_rep"] for row in cohort),
                    "ranks": sum(row[group]["mass"] is not None for row in cohort),
                    **{rule: {"passes": value, "wilson95": power.interval(value, n)}
                       for rule, value in successes.items()},
                }
            for rule in ("tight", "relaxed"):
                entry[rule + "_adequate"] = (
                    n == CASES and entry["stable"][rule]["wilson95"][0] >= .75
                    and entry["switched"][rule]["wilson95"][1] <= .125
                )
            cells.append(entry)
    return cells


def main():
    started = time.monotonic()
    tiny = exact_small()
    journal = []
    audited = exact = 0
    with (screen.BULK / "scale_journal.jsonl").open("w") as stream:
        for case in range(CASES):
            if time.monotonic() - started > LIMIT:
                break
            for index, eta in enumerate(STRENGTHS):
                source, target, ordinary, banks, stable, base, switched = build_laws(case, index)
                train_rows, stable_rows, switched_rows = [], [], []
                for rep in range(1, max(SCALES) + 1):
                    for body, length in enumerate(screen.LENGTHS):
                        tape = [source.random() for _ in range(length)]
                        yes = power.sample_word(ordinary, stable, banks, Q, eta, base, tape)
                        if body < 6:
                            add_rows(yes, target[0], body, train_rows, rep)
                        else:
                            add_rows(yes, target[0], body, stable_rows, rep)
                            law, initial = switched[body - 6]
                            alt = power.sample_word(ordinary, law, banks, Q, eta, initial, tape)
                            add_rows(alt, target[0], body, switched_rows, rep)
                    if rep in SCALES:
                        audit = case % 64 == 0
                        stable_result, n0 = evaluate(train_rows + stable_rows, target, False, audit)
                        switched_result, n1 = evaluate(train_rows + switched_rows, target, True, audit)
                        exact += n0 + n1
                        audited += 2 * audit
                        record = {"case": case, "eta": eta, "replicates": rep,
                                  "stable": stable_result, "switched": switched_result}
                        journal.append(record)
                        stream.write(json.dumps(record, separators=(",", ":")) + "\n")
                stream.flush()
            if (case + 1) % 32 == 0:
                print(f"Exposure grid: {case + 1} pairs per cell", flush=True)
    screen.write_json(screen.RESULTS / "scale.json", {
        "cells": report(journal), "capped": len(journal) != len(STRENGTHS) * len(SCALES) * CASES,
        "tiny_assignments": tiny, "audited_packet_scales": audited, "independent_exact_ranks": exact,
        "seconds": time.monotonic() - started,
    })


if __name__ == "__main__":
    main()
