#!/usr/bin/env python3
"""Recalibrate the descriptive short suffix against shared-clock structure."""

import json
import random
import time
from collections import Counter
from itertools import combinations
from pathlib import Path

from clauses import CUTOFF, NOTE, NULL_DRAWS, ROOT, Packet, physical_plant, read_eyes, sha256
from suffixes import GLYPH_CAP, SCOPES, fits_scope, independent_catalog, pattern, primary_catalog, same_chart

SEED = 2026120428822669
SHORT = ("ETC", " ETC")
RESULT = ROOT / "results/work/W288/clock_null.json"


def column(values, index):
    return tuple(panel[index] for panel in values if index < len(panel))


def partitions(values):
    return [pattern(column(values, index)) for index in range(max(map(len, values)))]


def clock_shuffle(rng, packet):
    values = [list(panel[:CUTOFF + 1]) for panel in packet.values]
    attempts = []
    for index in range(CUTOFF + 1, max(map(len, packet.values))):
        active = [i for i, panel in enumerate(packet.values) if index < len(panel)]
        labels = tuple(dict.fromkeys(packet.values[i][index] for i in active))
        for attempt in range(1, GLYPH_CAP + 1):
            chart = dict(zip(labels, rng.sample(range(83), len(labels))))
            draw = [chart[packet.values[i][index]] for i in active]
            if all(values[i][-1] != glyph for i, glyph in zip(active, draw)):
                for i, glyph in zip(active, draw):
                    values[i].append(glyph)
                attempts.append(attempt)
                break
        else:
            raise RuntimeError("shared-clock shuffle capped; null UNKNOWN")
    values = tuple(tuple(panel) for panel in values)
    assert tuple(map(len, values)) == tuple(map(len, packet.values))
    assert all(a[:CUTOFF + 1] == b[:CUTOFF + 1] for a, b in zip(values, packet.values))
    assert all(a != b for panel in values for a, b in zip(panel, panel[1:]))
    return Packet(values, packet.row_pairs), attempts


def aligned_upper_bounds(packet):
    upper = Counter()
    exact = Counter()
    for a, b in combinations(range(len(packet.values)), 2):
        first, second = packet.values[a], packet.values[b]
        first_rows, second_rows = packet.row_pairs[a], packet.row_pairs[b]
        row_ends = [
            {row: index for index, row in enumerate(rows)} for rows in (first_rows, second_rows)
        ]
        for last in range(CUTOFF + 1, min(len(first), len(second))):
            for tokens in SHORT:
                start = last - len(tokens) + 1
                word = first[start:last + 1]
                if word != second[start:last + 1]:
                    continue
                exact_match = len(set(word)) == len(tokens)
                distances = [
                    ends[rows[last]] - last if rows[start] == rows[last] else -1
                    for rows, ends in zip((first_rows, second_rows), row_ends)
                ]
                for scope in SCOPES:
                    if all(fits_scope((None, last, slack, word), scope) for slack in distances):
                        upper[scope] += 1
                        exact[scope] += exact_match
    return upper, exact


def score(packet, physical):
    result = {scope: {"same_clock": 0, "different_clock": 0, "total": 0} for scope in SCOPES}
    for tokens in SHORT:
        _, local = primary_catalog(packet, tokens)
        independent = independent_catalog(physical, tokens)
        assert independent == local
        shared = same_chart(tokens, tokens, local, local)
        for left, right in shared:
            a, end_a, _, _ = left
            b, end_b, _, _ = right
            observed_a = physical.values[a][end_a - len(tokens) + 1:end_a + 1]
            observed_b = physical.values[b][end_b - len(tokens) + 1:end_b + 1]
            assert observed_a == observed_b and len(set(observed_a)) == len(tokens)
            for scope in SCOPES:
                if fits_scope(left, scope) and fits_scope(right, scope):
                    clock = "same_clock" if end_a == end_b else "different_clock"
                    result[scope][clock] += 1
                    result[scope]["total"] += 1
    bound, exact = aligned_upper_bounds(physical)
    assert all(result[scope]["same_clock"] == exact[scope] for scope in SCOPES)
    return result, dict(bound)


def main():
    start = time.perf_counter()
    packet, physical, hashes = read_eyes()
    pinned_partitions = partitions(packet.values)
    actual, upper = score(packet, physical)
    rng = random.Random(SEED)
    draws = []
    counts = Counter()
    for _ in range(NULL_DRAWS):
        shuffled, attempts = clock_shuffle(rng, packet)
        assert partitions(shuffled.values) == pinned_partitions
        row, bound = score(shuffled, physical_plant(shuffled))
        assert upper == bound
        draws.append(row)
        counts.update(attempts)
    tails = {
        metric: 1 + sum(draw["all"][metric] >= observed for draw in draws)
        for metric, observed in actual["all"].items()
    }
    receipt = {
        "input_sha256": hashes,
        "script_sha256": sha256(Path(__file__).read_bytes()),
        "run_note_sha256": sha256(NOTE.read_bytes()),
        "seed": SEED,
        "eye": actual,
        "aligned_upper_bound": upper,
        "nulls": draws,
        "inclusive_tails": tails,
        "tail_denominator": NULL_DRAWS + 1,
        "attempts": dict(counts),
        "seconds": time.perf_counter() - start,
    }
    RESULT.write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({
        "eye": actual, "bounds": upper, "tails": tails, "seconds": receipt["seconds"]
    }))


if __name__ == "__main__":
    main()
