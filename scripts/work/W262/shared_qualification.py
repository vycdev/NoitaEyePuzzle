"""Brute-force small joint period sets and check the analytic lower bounds."""

from collections import Counter
from itertools import product
from time import perf_counter, process_time

from replay import pairwise_periods
from screen import canonical_words, signature, write_report
from shared import find_shared
from shared_bound import pair_arms, short_gap_bound
from solver import check_limit

LAYOUTS = ((4, 4, 1), (5, 5, 1), (5, 5, 2), (6, 6, 1),
           (6, 6, 2), (6, 7, 1), (7, 7, 1), (7, 8, 1))


def observed_minima(length, left, right, deadline):
    minima = {}
    seen = {}
    checked = 0
    for word in canonical_words(length, length):
        check_limit(deadline)
        checked += 1
        spectra = []
        for a, b in (left, right):
            pattern = signature(word[a:b])
            if pattern not in seen:
                seen[pattern] = pairwise_periods(pattern)
            spectra.append(seen[pattern])
        pair = tuple(spectra)
        minimum = max(word) + 1
        if pair not in minima or minimum < minima[pair]:
            minima[pair] = minimum
    return minima, checked


def main():
    before = perf_counter()
    totals = Counter()
    details = []
    for a, b, offset in LAYOUTS:
        left, right = (0, a), (offset, offset + b)
        begin = process_time()
        deadline = begin + 90
        minima, checked = observed_minima(max(left[1], right[1]), left, right, deadline)
        menu = sorted(product({pair[0] for pair in minima}, {pair[1] for pair in minima}))
        counts = Counter(joint_partitions=checked)
        for first, second in menu:
            if first[0] != second[0]:
                continue
            check_limit(deadline)
            true_minimum = minima.get((first, second))
            expected = true_minimum is not None and true_minimum <= 3
            intervals = ((*left, first), (*right, second))
            result = find_shared(intervals, first[0], deadline)
            assert result["status"] == ("SAT" if expected else "EXHAUSTED")
            counts["ternary_yes" if expected else "ternary_no"] += 1
            if true_minimum is None:
                counts["no_joint_word_on_any_alphabet"] += 1
            arms = pair_arms(left, right, {left: first, right: second})
            if arms is not None and true_minimum is not None:
                bound, _ = short_gap_bound(arms[0], replay=True)
                assert bound <= true_minimum
                counts["bound_equal" if bound == true_minimum else "bound_strict"] += 1
        details.append({"layout": [a, b, offset], **counts, "cpu_seconds": process_time() - begin})
        totals.update(counts)
    report = {"layouts": details, "totals": totals, "wall_seconds": perf_counter() - before}
    write_report("shared_qualification.json", report)
    print(report, flush=True)


if __name__ == "__main__":
    main()
