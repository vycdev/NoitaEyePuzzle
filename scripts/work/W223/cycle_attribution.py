"""Reconstruct where the fixed period-34 score loses support after body removal."""

import time
from collections import Counter
from itertools import combinations

from audit import GENERATED, RESULTS, read_json, read_lines
from audit_origins import PAIRS, cross_geometry, literal_edges
from audit_robust import score_from_margins
from withhold_four import GEOMETRY, edge_counts, subset_profiles
from run import write_json

EPSILON = 1e-12


def effective_cutoff(path, method):
    references = read_json(path)["references"]
    return max(sorted(values[method], reverse=True)[19] for values in references.values())


def margins(rows):
    return [(sum(row), row[33] + row[67]) for row in rows]


def literal_score(hits, exposures, subset):
    count = on_count = total = on_total = 0
    for (left, right), hit, exposure in zip(PAIRS, hits, exposures):
        if left in subset and right in subset:
            count += hit[0]
            on_count += hit[1]
            total += exposure[0]
            on_total += exposure[1]
    return score_from_margins(count, total, on_count, on_total)


def main():
    start = time.perf_counter()
    cutoff_seven = effective_cutoff(RESULTS / "robust_calibration.json", "robust_cross")
    cutoff_five = effective_cutoff(RESULTS / "four_calibration.json", "robust_five")
    exposures = margins(cross_geometry())
    counts = {}
    examined = 0
    for case in read_lines(GENERATED / "four_held_out.jsonl"):
        if case["period"] not in (17, 34):
            continue
        for size in (7, 8):
            arm = f"cycle_{size}"
            packet = case["copies"][arm]["hist"]
            primary_hits = edge_counts(packet)
            direct_hits = margins(literal_edges(packet))
            seven, five = [], []
            for retained, (_, edges, geometry) in zip((7, 5), GEOMETRY):
                production = subset_profiles(primary_hits, edges, geometry)
                independent = {
                    subset: literal_score(direct_hits, exposures, subset)
                    for subset in combinations(range(9), retained)
                }
                assert all(abs(one[32] - other) <= 1e-14
                           for one, other in zip(production, independent.values()))
                if retained == 7:
                    seven = list(independent.values())
                else:
                    five = independent

            recipients = case["order"][1:size + 1]
            cycle = list(zip(recipients, recipients[1:] + recipients[:1]))
            zero, nonzero = [], []
            for subset, value in five.items():
                retained_edge = any(donor in subset and receiver in subset for donor, receiver in cycle)
                (nonzero if retained_edge else zero).append(value)
            assert len(zero) == case["five_zero_subsets"][arm]
            seven_min, five_min = min(seven), min(five.values())
            counter = counts.setdefault(f"{case['period']}/{arm}", Counter())
            counter["cases"] += 1
            counter["seven_pass_seven_cutoff"] += seven_min > cutoff_seven + EPSILON
            counter["seven_pass_five_cutoff"] += seven_min > cutoff_five + EPSILON
            counter["five_pass_seven_cutoff"] += five_min > cutoff_seven + EPSILON
            counter["five_pass_five_cutoff"] += five_min > cutoff_five + EPSILON
            counter["zero_group_has_lower_minimum"] += min(zero) < min(nonzero)
            counter["zero_group_decisive_at_five_cutoff"] += (
                min(zero) <= cutoff_five + EPSILON < min(nonzero)
            )
            examined += 1
    assert examined == 96
    write_json(RESULTS / "cycle_attribution.json", {
        "seconds": time.perf_counter() - start, "height_at_34": counts,
        "cutoffs": {"seven": cutoff_seven, "five": cutoff_five},
        "independent_subset_score_checks": examined * (36 + 126),
    })


if __name__ == "__main__":
    main()
