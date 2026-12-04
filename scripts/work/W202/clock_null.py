"""Exact same-shape null for the widened common-clock screen."""

from collections import Counter
from itertools import combinations, product
import json
from math import comb, prod
from time import perf_counter

from issue_controls import orbit
from screen import HEAD, PANELS, RESULTS, TAILS, read_eyes
from shared_clocks import close, grade


def binary_profile(text, a, b):
    observed = {}
    for letter, x, y in zip(text, a, b):
        equal = x == y
        if observed.setdefault(letter, equal) != equal:
            return None
    return observed


def trace_fiber_bound(tail, variants):
    head_symbols = sorted(set(HEAD))
    letters = sorted(set(tail).intersection(head_symbols))
    traces = [dict(zip(tail, variant)) for variant in variants]
    minimum_size = len(variants)
    for bits in product((False, True), repeat=len(head_symbols)):
        status = dict(zip(head_symbols, bits))
        sizes = Counter(tuple(status[trace[letter]] for letter in letters) for trace in traces)
        minimum_size = min(minimum_size, min(sizes.values()))
    groups = Counter(Counter(tail)[letter] for letter in letters)
    max_patterns = prod(comb(n, n // 2) for n in groups.values())
    assert minimum_size * max_patterns == len(variants)
    return {"minimum_fiber": minimum_size, "orbit_size": len(variants),
            "maximum_binary_patterns": max_patterns, "known_multiplicity_group_sizes": sorted(groups.values())}


def main():
    clock = perf_counter()
    eyes, _ = read_eyes()
    variants = [orbit(tail)[0] for tail in TAILS]
    bounds = [trace_fiber_bound(tail, values) for tail, values in zip(TAILS, variants)]
    source = TAILS[1]
    assert len(TAILS[0]) < sum(letter in HEAD for letter in source) == 21
    orbits = [dict(zip(source, variant)) for variant in variants[1]]
    accepted = [0] * len(orbits)
    recorded = [None] * len(orbits)
    settings = Counter()
    observed_starts, observed_gaps = Counter(), Counter()
    for p, q in combinations(range(len(PANELS)), 2):
        first, second = eyes[p], eyes[q]
        for start in range(25):
            end_head = start + len(HEAD)
            heads = first[start:end_head], second[start:end_head]
            head = binary_profile(HEAD, *heads)
            training = close((HEAD, HEAD), heads)
            assert (head is None) == (training is None)
            for gap in range(25):
                begin = end_head + gap
                end = begin + len(source)
                if end > min(len(first), len(second)):
                    settings["incomplete"] += 1
                    continue
                if first[:end] == second[:end]:
                    settings["identical_through_overlap"] += 1
                    continue
                if training is None:
                    settings["issuer"] += 1
                    continue
                observed = first[begin:end], second[begin:end]
                issue = binary_profile(source, *observed)
                observed_grade, predictions = grade(training, (source, source), heads, observed)
                fixed_pass = issue is not None and all(head[letter] == issue[letter] for letter in issue if letter in head)
                assert fixed_pass == (observed_grade == "compatible")
                if fixed_pass:
                    assert len(predictions) == 21
                    observed_starts[start] += 1
                    observed_gaps[gap] += 1
                settings["after_issuer"] += 1
                if issue is None:
                    continue
                for i, mapping in enumerate(orbits):
                    if any(head[name] != required for letter, required in issue.items()
                           if (name := mapping[letter]) in head):
                        continue
                    accepted[i] += 1
                    if recorded[i] is None:
                        variant = variants[1][i]
                        verified, calls = grade(training, (variant, variant), heads, observed)
                        assert verified == "compatible" and len(calls) == 21
                        recorded[i] = {"start": start, "gap": gap, "pair": [PANELS[p], PANELS[q]]}
    fixed_index = variants[1].index(source)
    assert accepted[fixed_index] == sum(observed_starts.values()) > 0
    eligible = sum(count > 0 for count in accepted)
    result = {
        "specificity_bounds": bounds,
        "stage_counts": dict(settings),
        "long_variant_count": len(orbits),
        "short_variant_count": len(variants[0]),
        "fixed_score_21_placements": accepted[fixed_index],
        "fixed_score_21_by_start": dict(sorted(observed_starts.items())),
        "fixed_score_21_by_gap": dict(sorted(observed_gaps.items())),
        "null_upper_tail": [eligible, len(orbits)],
        "paired_orbit_upper_tail": [eligible * len(variants[0]), len(orbits) * len(variants[0])],
        "long_variants": [{"text": quote, "placements": n, "first_replay": row}
                          for quote, n, row in zip(variants[1], accepted, recorded)],
        "seconds": perf_counter() - clock,
    }
    (RESULTS / "clock_null.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "long_variants"}))


if __name__ == "__main__":
    main()
