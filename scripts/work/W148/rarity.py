"""Exact necessary-condition bounds on rare-pool coverage and comparator wins."""

from collections import Counter, defaultdict
from fractions import Fraction
from math import comb, factorial
import json

from common import CASES, OUTPUT, case_directory, dump, load


def total_distribution(law):
    dist = {0: Fraction(1)}
    for _ in range(12):
        next_dist = defaultdict(Fraction)
        for total, chance in dist.items():
            for width, p in enumerate(law, 1):
                next_dist[total + width] += chance * p
        dist = next_dist
    return dict(dist)


def multinomial_distribution(law):
    dist = defaultdict(Fraction)
    for a in range(13):
        for b in range(13 - a):
            for c in range(13 - a - b):
                d = 12 - a - b - c
                arrange = factorial(12) // (factorial(a) * factorial(b) * factorial(c) * factorial(d))
                dist[a + 2 * b + 3 * c + 4 * d] += (
                    arrange * law[0] ** a * law[1] ** b * law[2] ** c * law[3] ** d
                )
    return dict(dist)


def joint_bound(eligible, variable):
    counts = {(0, 0): Fraction(1)}
    for _ in range(CASES):
        update = defaultdict(Fraction)
        for (coverage, wins), probability in counts.items():
            update[coverage, wins] += probability * (1 - eligible)
            update[coverage + 1, wins] += probability * eligible * (1 - variable)
            update[coverage + 1, wins + 1] += probability * eligible * variable
        counts = update
    return sum(value for (coverage, wins), value in counts.items() if coverage >= 18 and wins >= 12)


def binomial_check(eligible, variable):
    bound = Fraction(0)
    for coverage in range(18, CASES + 1):
        outside = comb(CASES, coverage) * eligible ** coverage * (1 - eligible) ** (CASES - coverage)
        inside = sum(comb(coverage, wins) * variable ** wins * (1 - variable) ** (coverage - wins)
                     for wins in range(12, coverage + 1))
        bound += outside * inside
    return bound


def evaluate():
    receipt = load(OUTPUT / "main.json")
    rows = []
    for case, row in enumerate(receipt["rows"]):
        panel = load(case_directory("main", "training", case) / "linked.json")
        pool = row["pool"]
        counts = Counter(glyph for body in panel for glyph in body["glyphs"])
        counts_at_rarity = sorted(counts.values())[15]
        reserved_total = sum(counts[glyph] for glyph in pool)
        assert [counts[glyph] for glyph in pool] == row["pool_counts"]
        truth = load(case_directory("main", "truth", case) / "key.json")
        marker_edits = sum(len(event["control"]) for body in truth["bodies"][:7] for event in body["bursts"])
        assert reserved_total == marker_edits
        rows.append({"case": case, "cutoff": counts_at_rarity, "total": reserved_total,
                     "too_many_evenly_allocated": reserved_total > 3 * counts_at_rarity})
    grid = []
    for first in (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4), Fraction(17, 20)):
        extra = (1 - first) / 3
        law = (first, extra, extra, extra)
        variable = 1 - sum(p * p for p in law) ** 2
        dist = total_distribution(law)
        assert dist == multinomial_distribution(law)
        for cutoff in range(4, 9):
            eligible = sum(mass for total, mass in dist.items() if total <= 3 * cutoff)
            bound = joint_bound(eligible, variable)
            assert bound == binomial_check(eligible, variable)
            grid.append({"singleton": str(first), "cap": cutoff,
                         "eligible_upper": float(eligible), "contrast_upper": float(variable),
                         "threshold_upper": float(bound)})
    summary = {"total_obstruction": sum(row["too_many_evenly_allocated"] for row in rows),
               "cutoff_counts": Counter(row["cutoff"] for row in rows),
               "marker_totals": [min(row["total"] for row in rows), max(row["total"] for row in rows)],
               "formula": "12 IID training widths, 4 IID holdout widths, 24 IID packets; "
                          "threshold coverage>=18 and eligible-and-variable>=12"}
    dump(OUTPUT / "rarity.json", {"summary": summary, "rows": rows, "grid": grid})
    print(json.dumps({**summary, "grid": grid}, sort_keys=True))


if __name__ == "__main__":
    evaluate()
