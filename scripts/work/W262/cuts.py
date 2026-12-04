"""Exact independent-seam controls for the fixed 12 atlas representatives."""

import json
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import prod
from time import perf_counter, process_time

from constructive import binary_certificate
from screen import OUT, checked_result, load_atlas, write_report
from solver import check_limit
from work.W007.delayed_parity import no_doubles


def seam_menu(entries):
    menu = []
    for entry in entries:
        deadline = process_time() + 90
        word = entry["signature"]
        rows = []
        rejected = []
        for cut in range(len(word)):
            check_limit(deadline)
            candidate = word[cut:] + word[:cut]
            if not no_doubles(candidate):
                rejected.append(cut)
                continue
            result = checked_result(candidate, deadline)
            alternate = binary_certificate(len(candidate), result["periods"], deadline)
            assert result["status"] == alternate["status"]
            rows.append({"cut": cut, **result})
        assert rows[0]["cut"] == 0
        menu.append({"id": entry["id"], "rows": rows, "rejected_cuts": rejected,
                     "unsat_cuts": [row["cut"] for row in rows if row["status"] == "UNSAT"]})
    return menu


def exact_score_distribution(menu):
    counts = [1]
    margins = []
    for entry in menu:
        passes = len(entry["rows"]) - len(entry["unsat_cuts"])
        fails = len(entry["unsat_cuts"])
        margins.append((passes, fails))
        expanded = [0] * (len(counts) + 1)
        for i, count in enumerate(counts):
            expanded[i] += count * passes
            expanded[i + 1] += count * fails
        counts = expanded

    by_subset = [0] * len(counts)
    for count in range(len(counts)):
        for chosen in combinations(range(len(margins)), count):
            by_subset[count] += prod(pair[i in chosen] for i, pair in enumerate(margins))
    assert counts == by_subset
    assert sum(counts) == prod(sum(pair) for pair in margins)
    return counts


def main():
    start = perf_counter()
    entries, _ = load_atlas()
    primary = json.loads((OUT / "screen.json").read_text(encoding="utf-8"))
    threshold, upper_threshold = primary["eye_score_range"]
    assert threshold == upper_threshold
    menu = seam_menu(entries)
    assert sum(0 in entry["unsat_cuts"] for entry in menu) == threshold
    counts = exact_score_distribution(menu)
    exact = Fraction(sum(counts[threshold:]), sum(counts))
    report = {"rows": menu, "distribution": counts, "upper_tail_fraction": [exact.numerator, exact.denominator],
              "upper_tail": float(exact), "wall_seconds": perf_counter() - start}
    write_report("cuts.json", report, compact=True)
    print("Admissible", sum(len(entry["rows"]) for entry in menu),
          "rejected", sum(len(entry["rejected_cuts"]) for entry in menu))
    print("By leg:", [(row["id"], len(row["rows"]), row["unsat_cuts"]) for row in menu])
    print("Exact upper tail", exact, float(exact), "wall seconds", report["wall_seconds"])


if __name__ == "__main__":
    main()
