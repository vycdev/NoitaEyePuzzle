"""Follow-up B. Exact rotation ranks over every generating offset."""

import itertools
import math
import time
from bisect import bisect_left
from collections import Counter

from audit import check_solution, independent_books, independent_counts, independent_scores, physical
from clock_search import models, solve_ticket
from protocol import (
    CALIBRATION, DOSE, HALF, MOD, OUT, PALETTES, PREFIX, REACH, SIZE, SUBSETS,
    TRAIN, difference, read, rng_for, utc, write,
)
from rotation import half_pairs
from sampling import draw_window, encode, load_books, sample_text, train

LAYOUTS = 12
CHECK_OFFSETS = {1, 2, 41, 82}
ORDERED_SUBSETS = tuple(phases for phases, _ in SUBSETS)


def count_at_least(values, limit):
    """Count qualifying four-subsets; permutations of gains do not change the count."""
    values = sorted(values)
    size = len(values)
    if sum(values[-4:]) < limit:
        return 0
    if sum(values[:4]) >= limit:
        return math.comb(size, 4)
    total = 0
    for i in range(size - 3):
        for j in range(i + 1, size - 2):
            pair = values[i] + values[j]
            if pair + values[-2] + values[-1] < limit:
                continue
            for k in range(j + 1, size - 1):
                start = bisect_left(values, limit - pair - values[k], k + 1)
                total += size - start
    return total


def tiny_vectors():
    n = 0
    for length in range(4, 8):
        for values in itertools.combinations_with_replacement(range(4), length):
            exact = [sum(subset) for subset in itertools.combinations(values, 4)]
            for limit in range(-1, 14):
                assert count_at_least(values, limit) == sum(value >= limit for value in exact)
                n += 1
    return n


def paired_layout(books, language, ordinal):
    seed = ("reach", language, ordinal)
    used = []
    rng = rng_for(*seed, "source")
    edition = books[language]
    case = sample_text(edition, CALIBRATION, used, rng)
    window, head = draw_window(edition, CALIBRATION, PREFIX, used, rng)
    independent = case["text"]
    shared = [list(head) + body[PREFIX:] for body in independent]
    phase_set = tuple(sorted(rng_for(*seed, "phases").sample(range(HALF), DOSE)))
    return case["windows"], window, phase_set, {"independent": independent, "shared_head": shared}


def normalized_counts(arm):
    # The first and second bins of a phase have the same baseline translation.
    base = half_pairs(arm[:6], HALF, MOD)
    lcm = math.lcm(*(exposure for _, exposure in base.values()))
    return [
        tuple(value * (lcm // exposure) for value in row)
        for _, (row, exposure) in sorted(base.items())
    ]


def realized_gains(bands, sites, delta):
    active = set(sites)
    return [
        tuple(row[(test - delta) % MOD] - row[-delta % MOD]
              if phase in active else row[test] - row[0]
              for test in range(MOD))
        for phase, row in enumerate(bands)
    ]


def measure(bands, sites, delta):
    gains = realized_gains(bands, sites, delta)
    chosen_merit = sum(max(0, gains[phase][delta]) for phase in sites)
    rank = 1
    best = None
    for test in range(1, MOD):
        per_phase = tuple(max(0, phase[test]) for phase in gains)
        positive = sorted(((-value, phase) for phase, value in enumerate(per_phase) if value > 0))
        four = positive[:DOSE]
        merit = sum(value for value, _ in four)
        hypothesis = merit, test, tuple(phase for _, phase in four)
        if best is None or hypothesis < best:
            best = hypothesis
        if test == delta:
            for candidate in ORDERED_SUBSETS:
                candidate_merit = sum(per_phase[phase] for phase in candidate)
                rank += candidate_merit > chosen_merit or (
                    candidate_merit == chosen_merit and candidate < sites
                )
        else:
            rank += count_at_least(per_phase, chosen_merit + (test > delta))
    _, prediction, phase_prediction = best
    assert 1 <= rank <= SIZE
    return rank, prediction == delta, len(set(phase_prediction) & set(sites)), prediction, phase_prediction


def full_checks(text, delta, sites, tables, audit_tables, cutoffs, measured):
    second = dict.fromkeys(sites, delta)
    cipher = [encode(body, second) for body in text]
    assert physical(text, second) == cipher
    row = solve_ticket(cipher, tables, cutoffs)
    assert row["status"] == "complete"
    rank = check_solution(cipher, row, audit_tables, cutoffs, truth=(delta, sites))
    measured_rank, _, _, predicted_offset, predicted_sites = measured
    assert rank == measured_rank
    assert row["rotation"]["delta"] == predicted_offset
    assert row["rotation"]["phases"] == list(predicted_sites)
    offer = row["offer"]
    return {
        "offset": delta, "rank": rank, "offer_exact": bool(offer and offer["text"] == text),
        "offer_changes": difference(offer["text"], text) if offer else None,
        "distinct_legal_keys": len({(c["key"][0], tuple(c["key"][1])) for c in row["census"]}),
        "earlier_legal_cells": sum(c["rotation_rank"] < rank for c in row["census"]),
        "seconds": row["cpu_seconds"],
    }


def main():
    started = utc()
    cpu_start = time.process_time()
    tiny = tiny_vectors()
    books = load_books()
    counts = train(books, TRAIN)
    assert independent_books() == books and independent_counts(books) == counts
    tables, audit_tables = models(counts), independent_scores(counts)
    cutoffs = read(OUT / "freeze.json")["cutoffs"]
    records = []
    for language in PALETTES:
        for ordinal in range(1, LAYOUTS + 1):
            windows, head, sites, arms = paired_layout(books, language, ordinal)
            for name, text in arms.items():
                bands = normalized_counts(text)
                measures = []
                audits = []
                for delta in range(1, MOD):
                    rank, rotation, overlap, prediction, predicted_sites = measured = measure(
                        bands, sites, delta
                    )
                    lex = (delta - 1) * len(SUBSETS) + ORDERED_SUBSETS.index(sites) + 1
                    measures.append([delta, rank, rotation, overlap, lex])
                    if delta in CHECK_OFFSETS:
                        audits.append(full_checks(text, delta, sites, tables, audit_tables, cutoffs,
                                                  measured))
                records.append({
                    "language": language, "ordinal": ordinal, "arm": name, "phase_set": sites,
                    "source_windows": windows, "shared_head_window": head, "values": measures,
                    "audit": audits,
                })
                print(language, ordinal, name, "rank 1", sum(i[1] == 1 for i in measures),
                      flush=True)
    write(OUT / "reach.json", {
        "started": started, "finished": utc(), "cpu_seconds": time.process_time() - cpu_start,
        "toy": {"lengths": [4, 5, 6, 7], "gain_values": [0, 1, 2, 3],
                "inclusive_threshold_range": [-1, 13], "comparisons": tiny},
        "columns": ["offset", "true_rank", "offset_exact", "overlap", "lex_rank"],
        "reach_thresholds": list(REACH), "uniform_expected_reach": [[k, SIZE] for k in REACH],
        "total_packets": len(records) * (MOD - 1), "rows": records,
    })


if __name__ == "__main__":
    main()
