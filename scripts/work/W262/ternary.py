"""Find ternary witnesses for the checked binary obstructions."""

import json
from itertools import permutations, product
from time import perf_counter, process_time

from replay import pairwise_periods
from screen import OUT, canonical_words, periods_of, write_report
from solver import CpuLimit, check_limit

ALPHABET = (0, 1, 2)


def contains_border(word, shift):
    forward = {}
    inverse = {}
    for a, b in zip(word, word[shift:]):
        if forward.setdefault(a, b) != b or inverse.setdefault(b, a) != a:
            return False
    return True


def find_ternary(length, periods, deadline):
    longest = length - min(periods, default=length)
    arm_checks = 0
    retained = 0
    checks = 0
    try:
        if longest and 2 * longest <= length:
            # Positive borders no longer than this overlap are inherited from
            # the selected first arm. The remainder can only add larger borders.
            arm_periods = tuple(longest - (length - p) for p in periods if length - p < longest)
            for first in canonical_words(longest, 3):
                check_limit(deadline)
                arm_checks += 1
                if periods_of(first) != arm_periods:
                    continue
                retained += 1
                for rename in permutations(ALPHABET, max(first) + 1):
                    last = tuple(rename[label] for label in first)
                    for middle in product(ALPHABET, repeat=length - 2 * longest):
                        check_limit(deadline)
                        word = first + middle + last
                        checks += 1
                        if not any(contains_border(word, p) for p in range(1, length - longest)):
                            assert pairwise_periods(word) == periods
                            return {"status": "SAT", "word": word, "first_arms": arm_checks,
                                    "retained_arms": retained, "full_words": checks, "overlap": longest}
        else:
            for word in canonical_words(length, 3):
                check_limit(deadline)
                checks += 1
                if periods_of(word) == periods:
                    assert pairwise_periods(word) == periods
                    return {"status": "SAT", "word": word, "first_arms": arm_checks,
                            "retained_arms": retained, "full_words": checks, "overlap": longest}
        status = "EXHAUSTED"
    except CpuLimit:
        status = "UNKNOWN"
    return {"status": status, "first_arms": arm_checks,
            "retained_arms": retained, "full_words": checks, "overlap": longest}


def qualify():
    start = process_time()
    counts = []
    for length in range(1, 9):
        binary = {pairwise_periods(word) for word in product((0, 1), repeat=length)}
        ternary = set()
        negatives = set()
        if length <= 7:
            ternary = {pairwise_periods(word) for word in product(ALPHABET, repeat=length)}
            if length > 1:
                negatives = {
                    tuple(i for i, flag in enumerate(flags, length - length // 2) if flag) + (length - 1,)
                    for flags in product((0, 1), repeat=length // 2 - 1)
                } - ternary
        for periods in sorted(binary | ternary | negatives):
            result = find_ternary(length, periods, start + 90)
            expected = "EXHAUSTED" if periods in negatives else "SAT"
            assert result["status"] == expected, (length, periods, result)
        counts.append({"length": length, "binary_sets": len(binary), "ternary_sets": len(ternary),
                       "independent_negative_sets": len(negatives), "cases": len(binary | ternary | negatives)})
    return {"rows": counts, "cpu_seconds": process_time() - start}


def target_menu(localization):
    menu = {}
    for row in localization["rows"]:
        minimal = set(map(tuple, row["inclusion_minimal"]))
        for failure in row["failures"]:
            start, end = failure["start"], failure["end"]
            if (start, end) in minimal or end - start == row["length"]:
                key = end - start, tuple(failure["periods"])
                menu.setdefault(key, []).append({"id": row["id"], "crop": [start, end],
                                                 "legs": failure["legs"]})
    return menu


def main():
    start = perf_counter()
    qualification = qualify()
    data = json.loads((OUT / "localization.json").read_text(encoding="utf-8"))
    results = []
    for (length, periods), cases in target_menu(data).items():
        cpu = process_time()
        result = find_ternary(length, periods, cpu + 90)
        if result["status"] == "SAT":
            assert len(set(result["word"])) == 3
        results.append({"length": length, "periods": periods, "cases": cases, **result,
                        "cpu_seconds": process_time() - cpu})
        print(length, periods, result["status"], result.get("word"),
              "candidates", result["full_words"], flush=True)
    write_report("ternary.json", {"qualification": qualification, "rows": results,
                                  "wall_seconds": perf_counter() - start}, compact=True)


if __name__ == "__main__":
    main()
