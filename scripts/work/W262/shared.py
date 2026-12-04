"""Look for a shared ternary period witness on two overlapping intervals."""

import json
from itertools import permutations, product
from time import perf_counter, process_time

from replay import pairwise_periods
from screen import OUT, canonical_words, periods_of, write_report
from shared_bound import bounded_gap_words
from solver import CpuLimit, check_limit
from ternary import ALPHABET, contains_border


def arm_periods(length, shift, periods):
    overlap = length - shift
    return tuple(p - shift for p in periods if p > shift and p - shift < overlap)


def renamed_arms(arm, alphabet):
    labels = sorted(set(arm))
    for choices in permutations(alphabet, len(labels)):
        mapping = dict(zip(labels, choices))
        yield tuple(mapping[label] for label in arm)


def full_matches(word, windows, shift):
    # The arms ensure all periods at and above the supplied shift. Check the
    # shorter shifts, which do not follow from the renamed arms.
    for left, right, periods in windows:
        segment = word[left:right]
        for p in range(1, shift):
            if contains_border(segment, p) != (p in periods):
                return False
    return True


def find_shared(windows, shift, deadline, alphabet=ALPHABET, min_gap=0):
    length = max(right for _, right, _ in windows)
    front_end = length - shift
    suffixes = [(left + shift, right) for left, right, _ in windows]
    gap = [
        i for i in range(front_end, length)
        if not any(start <= i < end for start, end in suffixes)
    ]
    assert min(left for left, _, _ in windows) == 0
    assert all(shift in periods for _, _, periods in windows)
    arms_checked = 0
    arms_retained = 0
    words_checked = 0

    try:
        first_arms = (bounded_gap_words(front_end, len(alphabet), min_gap) if min_gap
                      else canonical_words(front_end, len(alphabet)))
        for first in first_arms:
            check_limit(deadline)
            arms_checked += 1
            arms = [first[left:right - shift] for left, right, _ in windows]
            if any(periods_of(arm) != arm_periods(right - left, shift, periods)
                   for arm, (left, right, periods) in zip(arms, windows)):
                continue
            arms_retained += 1
            for renamed in product(*(renamed_arms(arm, alphabet) for arm in arms)):
                check_limit(deadline)
                assigned = {i: bit for i, bit in enumerate(first)}
                compatible = True
                for (start, end), arm in zip(suffixes, renamed):
                    for i, bit in zip(range(start, end), arm):
                        if assigned.setdefault(i, bit) != bit:
                            compatible = False
                            break
                    if not compatible:
                        break
                if not compatible:
                    continue
                for bridge in product(alphabet, repeat=len(gap)):
                    check_limit(deadline)
                    words_checked += 1
                    complete = {**assigned, **dict(zip(gap, bridge))}
                    word = tuple(complete[i] for i in range(length))
                    if full_matches(word, windows, shift):
                        assert all(pairwise_periods(word[left:right]) == periods
                                   for left, right, periods in windows)
                        return {"status": "SAT", "word": word, "arms_checked": arms_checked,
                                "arms_retained": arms_retained, "words_checked": words_checked,
                                "unassigned_gap": gap}
        status = "EXHAUSTED"
    except CpuLimit:
        status = "UNKNOWN"
    return {"status": status, "arms_checked": arms_checked,
            "arms_retained": arms_retained, "words_checked": words_checked, "unassigned_gap": gap}


def qualify():
    cpu = process_time()
    oracle = {
        (pairwise_periods(word[:4]), pairwise_periods(word[1:]))
        for word in product(ALPHABET, repeat=5)
    }
    planted = (0, 1, 0, 2, 0)
    planted_periods = (pairwise_periods(planted[:4]), pairwise_periods(planted[1:]))
    assert planted_periods in oracle
    spectra = sorted({pairwise_periods(word) for word in product(ALPHABET, repeat=4)})
    totals = {"SAT": 0, "EXHAUSTED": 0}
    for left, right in product(spectra, repeat=2):
        for shift in sorted(set(left) & set(right)):
            result = find_shared(((0, 4, left), (1, 5, right)), shift, cpu + 90)
            expected = "SAT" if (left, right) in oracle else "EXHAUSTED"
            assert result["status"] == expected, (left, right, shift, result)
            totals[expected] += 1
    return {"counts": totals, "planted_word": planted, "planted_periods": planted_periods,
            "cpu_seconds": process_time() - cpu}


def main():
    start = perf_counter()
    qualification = qualify()
    data = json.loads((OUT / "screen.json").read_text(encoding="utf-8"))
    rows = {row["id"]: row for row in data["targets"]}
    absolute = []
    for pid in ("P12", "P13"):
        row = rows[pid]
        leg = row["legs"][0]
        assert leg["body"] == "E4" and row["status"] == "UNSAT"
        absolute.append((leg["start"], leg["end"], tuple(row["periods"])))
    origin = min(left for left, _, _ in absolute)
    windows = [(left - origin, right - origin, periods) for left, right, periods in absolute]
    cpu = process_time()
    result = find_shared(windows, 17, cpu + 90)
    report = {"qualification": qualification, "body": "E4", "absolute_intervals": absolute,
              "origin": origin, "relative_intervals": windows, **result,
              "target_cpu_seconds": process_time() - cpu, "wall_seconds": perf_counter() - start}
    write_report("shared.json", report)
    print(report, flush=True)


if __name__ == "__main__":
    main()
