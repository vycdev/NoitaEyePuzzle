"""Exact conditional run test for extra focal-role memory, synthetic only."""

import itertools
import json
import math
import time
from collections import Counter
from functools import lru_cache

import power
import screen


Q = (1 / 81, .2, .65)
RHO = (0, .5, .85)
TOTAL = 1024
LIMIT = 900
FOCAL = 82
OUTCOME = -1
ROLE_BANK = (tuple(range(50, 75)), tuple(range(75, 82)))
ERROR_RATE = .25


def has_runs(mask):
    floors = [-1] + [i for i, blocked in enumerate(mask) if blocked] + [len(mask)]
    return tuple((left + 1, right) for left, right in zip(floors, floors[1:]) if right > left + 1)


RUNS = tuple(has_runs(mask) for mask in screen.MASK)


def skeletons(q, source):
    """Draw all centers and ordinary glyphs without using the role sequence."""
    for length in screen.LENGTHS:
        word = [source.randrange(50)]
        tape = []
        initial_error = source.random() < ERROR_RATE
        while len(word) < length:
            last = word[-1]
            if last == FOCAL:
                tape.append((len(word) - 1, source.random(), source.random(), source.random()))
                word.append(OUTCOME)
            elif last == OUTCOME:
                word.append(source.randrange(50))
            elif source.random() < q:
                word.append(FOCAL)
            else:
                ordinal = source.randrange(49)
                word.append(ordinal + int(ordinal >= last))
        yield word, tape, initial_error


def plant(carrier, rho):
    words = []
    residuals = []
    for skeleton, tape, error in carrier:
        word = skeleton.copy()
        errors = {}
        for at, persist, refresh, emission in tape:
            if persist >= rho:
                error = refresh < ERROR_RATE
            arm = int(word[at - 1] % 5 >= 2)
            bank = ROLE_BANK[arm ^ error]
            word[at + 1] = bank[int(emission * len(bank))]
            errors[at] = int(error)
        assert all(0 <= x <= 82 for x in word)
        assert all(a != b for a, b in zip(word, word[1:]))
        words.append(word)
        residuals.append(errors)
    bits_by_run = [
        [[errors[p] for p in range(start + 1, stop - 1) if p in errors] for start, stop in runs]
        for errors, runs in zip(residuals, RUNS)
    ]
    return words, bits_by_run


@lru_cache(maxsize=24_000)
def exact_body_distribution(run_lengths, ones):
    # Keep state as (ones placed, number of unlike edges, most recent bit).
    distribution = {(0, 0): 1}
    for run_length in run_lengths:
        states = {(count, transitions, None): weight for (count, transitions), weight in distribution.items()}
        for _ in range(run_length):
            advanced = Counter()
            for (count, transitions, previous), weight in states.items():
                for bit in (0, 1):
                    if count + bit <= ones:
                        added = previous is not None and previous != bit
                        advanced[(count + bit, transitions + added, bit)] += weight
            states = advanced
        distribution = Counter()
        for (count, transitions, _), weight in states.items():
            distribution[count, transitions] += weight
    result = tuple(sorted((transitions, weight) for (count, transitions), weight in distribution.items()
                          if count == ones))
    assert sum(weight for _, weight in result) == math.comb(sum(run_lengths), ones)
    return result


def combine(distributions, ceiling):
    # Values above the observed lower-tail boundary cannot return below it.
    combined = {0: 1}
    for dist in distributions:
        updated = Counter()
        for score, count in combined.items():
            for local_score, local_count in dist:
                if score + local_score <= ceiling:
                    updated[score + local_score] += count * local_count
        combined = updated
    return sum(combined.values())


def statistic_for_panel(runs):
    lengths = tuple(sorted(len(r) for r in runs if r))
    ones = sum(map(sum, runs))
    transitions = sum(a != b for run in runs for a, b in zip(run, run[1:]))
    observations = sum(lengths)
    edges = sum(max(0, length - 1) for length in lengths)
    return lengths, ones, transitions, observations, edges


def measure(panel_stats):
    feasible = sum(stats[4] > 0 for stats in panel_stats) >= 2
    total_changes = sum(stats[2] for stats in panel_stats)
    denominator = math.prod(math.comb(stats[3], stats[1]) for stats in panel_stats)
    if feasible:
        pieces = [exact_body_distribution(stats[0], stats[1]) for stats in panel_stats]
        hits = combine(pieces, total_changes)
    else:
        hits = None
    return {
        "occurrences": sum(stats[3] for stats in panel_stats),
        "edges": sum(stats[4] for stats in panel_stats), "changes": total_changes,
        "feasible": feasible, "qualified": feasible and 20 * hits <= denominator,
        "denominator": denominator, "tail_count": hits,
    }


def compositions(n):
    if n == 0:
        yield ()
    for first in range(1, n + 1):
        for tail in compositions(n - first):
            yield (first, *tail)


def exact_audit():
    allocations = comparisons = 0
    for n in range(9):
        for shape in compositions(n):
            breaks = set(itertools.accumulate(shape))
            exact = {}
            for bits in itertools.product((0, 1), repeat=n):
                changes = sum(bits[j - 1] != bits[j] for j in range(1, n) if j not in breaks)
                exact.setdefault(sum(bits), Counter())[changes] += 1
                allocations += 1
            for ones, histogram in exact.items():
                assert dict(exact_body_distribution(shape, ones)) == histogram
                for ceiling, expected in enumerate(itertools.accumulate(histogram[k] for k in range(n + 1))):
                    assert combine((tuple(histogram.items()),), ceiling) == expected
                    comparisons += 1
    # Two independent bodies coupled only by the summed statistic.
    left = exact_body_distribution((2, 1), 1)
    right = exact_body_distribution((3,), 2)
    for cutoff in range(5):
        left_words = [word for word in itertools.product((0, 1), repeat=3) if sum(word) == 1]
        right_words = [word for word in itertools.product((0, 1), repeat=3) if sum(word) == 2]
        explicit = sum(int(a[0] != a[1]) + int(b[0] != b[1]) + int(b[1] != b[2]) <= cutoff
                       for a, b in itertools.product(left_words, right_words))
        assert combine((left, right), cutoff) == explicit
        comparisons += 1
    return {"enumerated_allocations": allocations, "tails_compared": comparisons}


def replay_words(words, expected):
    # Infer the predecessor role and residual directly from observed glyphs.
    checked = 0
    for panel, word in enumerate(words):
        for (begin, end), bit_run in zip(RUNS[panel], expected[panel]):
            recovered = []
            for predecessor, glyph, successor in zip(word[begin:end - 2], word[begin + 1:end - 1],
                                                     word[begin + 2:end]):
                if glyph == FOCAL:
                    assert predecessor < 50 and 50 <= successor <= 81
                    observed_role = int(successor >= 75)
                    predecessor_role = int(predecessor % 5 > 1)
                    recovered.append(observed_role ^ predecessor_role)
                    checked += 1
            assert recovered == bit_run
    return checked


def aggregate(journal):
    table = {}
    for qi, q in enumerate(Q):
        for ri, rho in enumerate(RHO):
            rows = [case for case in journal if case["qi"] == qi and case["ri"] == ri]
            cell = {"q": q, "rho": rho, "completed": len(rows)}
            for geom in ("held", "all"):
                passed = sum(case[geom]["qualified"] for case in rows)
                cell[geom] = {
                    "passed": passed, "wilson95": power.interval(passed, len(rows)),
                    "feasible": sum(case[geom]["feasible"] for case in rows),
                    "edges": sum(case[geom]["edges"] for case in rows),
                    "occurrences": sum(case[geom]["occurrences"] for case in rows),
                }
            table[qi, ri] = cell
    for (qi, ri), cell in table.items():
        control = table[qi, 0]
        for geom in ("held", "all"):
            cell[geom]["adequate"] = (
                ri > 0 and cell["completed"] == control["completed"] == TOTAL
                and cell[geom]["wilson95"][0] >= .75 and control[geom]["wilson95"][1] <= .075
            )
    return list(table.values())


def main():
    started = time.monotonic()
    tiny = exact_audit()
    journal = []
    samples = replayed = 0
    sampling = screen.rng(88)
    audited = {block + sampling.randrange(64) for block in range(0, TOTAL, 64)}
    with (screen.BULK / "memory_journal.jsonl").open("w") as stream:
        for case in range(TOTAL):
            if time.monotonic() - started > LIMIT:
                break
            for qi, q in enumerate(Q):
                layout = list(skeletons(q, screen.rng(80 + qi, case)))
                shapes = None
                for ri, rho in enumerate(RHO):
                    words, by_run = plant(layout, rho)
                    stats = [statistic_for_panel(runs) for runs in by_run]
                    layout_check = [row[0] for row in stats]
                    if shapes is None:
                        shapes = layout_check
                    else:
                        assert shapes == layout_check
                    if case in audited:
                        samples += 1
                        replayed += replay_words(words, by_run)
                    row = {"case": case, "qi": qi, "ri": ri, "held": measure(stats[6:]), "all": measure(stats)}
                    journal.append(row)
                    stream.write(json.dumps(row, separators=(",", ":")) + "\n")
    cache = exact_body_distribution.cache_info()
    screen.write_json(screen.RESULTS / "memory.json", {
        "cells": aggregate(journal), "capped": len(journal) != len(RHO) * len(Q) * TOTAL,
        "tiny": tiny, "audit_cases": sorted(audited), "audited_packets": samples, "replayed_pairs": replayed,
        "dp_cache": cache._asdict(), "seconds": time.monotonic() - started,
    })


if __name__ == "__main__":
    main()
