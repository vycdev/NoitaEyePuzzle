"""Reconcile the W308 empirical zero counts with the exact directed score law."""

import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from work.W250.oracle import unlabelled_trails
from work.W250.screen import bigrams
from work.W308.framing import OUT, dump, load_eye, timestamp
from work.W308.native import anywhere_count
from work.W308.support import completion_count


def fraction(rate):
    return {"num": rate.numerator, "den": rate.denominator, "decimal": float(rate)}


def score_law():
    bodies, _, _, runs, _, slots = load_eye()
    support = json.loads((OUT / "support_eye.json").read_text(encoding="utf-8"))["widths"]
    assert not any(row["unresolved"] for row in support.values())
    assert support["5"]["certified"]["matching"] == 0
    inputs = support["4"]["certified"]
    assert len(inputs["panel_edges"]) == 1
    assert all(a + 4 <= b for group in slots[4] for a, b in zip(group, group[1:]))
    grouped = defaultdict(dict)
    for panel, start, order, count in support["4"]["certified_cross_positions"]:
        grouped[panel, tuple(order)][start] = count
    rates, details = {}, []
    for (panel, order), grid_count in grouped.items():
        lo, hi = next((lo, hi) for lo, hi in runs[panel]
                      if all(lo <= start and start + 4 <= hi for start in grid_count))
        sequence = bodies[panel][lo:hi]
        transitions = bigrams(sequence)
        assert min(transitions[e] for e in bigrams(order)) == 1
        total = completion_count(transitions, sequence[0], sequence[-1])
        present = sum(grid_count.values())
        anywhere = anywhere_count(sequence, order)
        assert 0 < present <= anywhere <= total
        oracle = None
        if total <= 100_000:
            trails = tuple(unlabelled_trails(sequence))
            oracle_counts = Counter(lo + pos for trail in trails for pos in range(len(sequence) - 3)
                                    if trail[pos:pos + 4] == order)
            assert len(trails) == total and sum(oracle_counts.values()) == anywhere
            assert {pos: n for pos, n in oracle_counts.items() if pos in slots[4][panel]} == grid_count
            oracle = len(trails)
        rates[panel, order] = Fraction(present, total)
        details.append({"panel": panel, "run": [lo, hi], "order": order, "grid_positions": len(grid_count),
                        "grid_trails": present, "run_trails": total, "exhaustively_replayed": oracle,
                        "grid_probability": fraction(rates[panel, order]), "unrestricted_trails": anywhere})
    for panel in inputs["panel_edges"][0]:
        orders = [order for p, order in rates if p == panel]
        for x, y in combinations(orders, 2):
            low, high = next((lo, hi) for lo, hi in runs[panel] if all(
                lo <= pos and pos + 4 <= hi for order in (x, y) for pos in grouped[panel, order]))
            table = bigrams(bodies[panel][low:high])
            assert any(table[e] == 1 for e in bigrams(x).keys() & bigrams(y).keys())
    keys = []
    summed = Fraction(0)
    for key, a, b, pairs in inputs["witnesses"]:
        (x, y), = pairs
        rate = rates[a, tuple(x)] * rates[b, tuple(y)]
        summed += rate
        keys.append({"key": key, "panels": [a, b], "probability": fraction(rate)})
    samples = json.loads((OUT / "eye.json").read_text(encoding="utf-8"))["euler"]["samples"]
    return {"legs": details, "keys": keys, "exact_score_pmf": [[[0, 0], fraction(1 - summed)],
                                                                  [[1, 1], fraction(summed)]],
            "expected_hits_in_sample": samples * float(summed),
            "zero_hits_probability": float(1 - summed) ** samples,
            "observed_tail": 1.0, "max_key_count_in_one_packet": 1}


if __name__ == "__main__":
    started, clock = timestamp(), perf_counter()
    result = score_law()
    result.update(start_utc=started, end_utc=timestamp(), elapsed_seconds=perf_counter() - clock)
    dump("exact_score", result)
    print(result["exact_score_pmf"], result["zero_hits_probability"], result["elapsed_seconds"])
