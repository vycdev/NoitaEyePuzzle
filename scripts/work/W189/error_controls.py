"""Exact menu-wide counts under three small transcription-error controls."""

import json
from collections import Counter, defaultdict
from itertools import combinations, product
from math import comb

from chart_support import (IDENTITY, ROOT, TARGET, UNIVERSE, acceptance, as_mask, axis_slices,
                           chart_catalogue, chart_id, forward_map, load_eyes, popcount, slice_acceptance)
from occurrence_radius import HAMMING


OUTCOMES = ("unique", "shares_best", "beaten")


def chart_rows(accepted, canonical, max_loss):
    return [(chart, support, len(canonical - support)) for chart, support in accepted.items()
            if 0 < len(canonical - support) <= max_loss]


def effect_groups(values, rows, observed):
    classes = defaultdict(list)
    empty = (0,) * len(rows)
    for value in sorted(values):
        if observed:
            effect = tuple(int(value not in support) for _, support, _ in rows)
        else:
            effect = tuple(int(value in support) for _, support, _ in rows)
        classes[effect].append(value)
    return classes, empty


def grouped_signatures(groups, empty, k):
    dp = [Counter() for _ in range(k + 1)]
    dp[0][empty] = 1
    for effect, members in groups.items():
        new = [Counter() for _ in range(k + 1)]
        limit = len(members)
        for already, counts in enumerate(dp):
            for signature, n in counts.items():
                for number in range(min(k - already, limit) + 1):
                    added = tuple(total + number * step for total, step in zip(signature, effect))
                    new[already + number][added] += n * comb(limit, number)
        dp = new
    return dp[k]


def literal_signatures(values, rows, observed, k):
    membership = [[value in support for value in range(125)] for _, support, _ in rows]
    signatures = {}
    counts = Counter()
    for subset in combinations(sorted(values), k):
        if observed:
            signature = tuple(k - sum(accepts[x] for x in subset) for accepts in membership)
        else:
            signature = tuple(sum(accepts[x] for x in subset) for accepts in membership)
        signatures[subset] = signature
        counts[signature] += 1
    return counts, signatures


def score_category(best_difference):
    if best_difference > 0:
        return "beaten"
    if best_difference == 0:
        return "shares_best"
    return "unique"


def compare_signatures(removal, addition, rows):
    deltas = tuple(x + y - row[2] for x, y, row in zip(removal, addition, rows))
    all_menu = score_category(max(deltas, default=-1))
    anchored = score_category(max((delta for delta, row in zip(deltas, rows) if row[0][0][0] == 0), default=-1))
    return all_menu, anchored, deltas


def add_totals(totals, categories, n):
    for menu, outcome in zip(("all", "center_anchored"), categories):
        totals[menu][outcome] += n


def counter_pair():
    return {menu: Counter(dict.fromkeys(OUTCOMES, 0)) for menu in ("all", "center_anchored")}


def total_from_signatures(removal_profiles, addition_profiles, rows):
    totals = counter_pair()
    per_chart = {chart_id(chart): Counter() for chart, _, _ in rows}
    for removal, n_removed in removal_profiles.items():
        for addition, n_added in addition_profiles.items():
            all_menu, anchored, deltas = compare_signatures(removal, addition, rows)
            n = n_removed * n_added
            add_totals(totals, (all_menu, anchored), n)
            for row, difference in zip(rows, deltas):
                per_chart[chart_id(row[0])][score_category(difference)] += n
    return totals, per_chart


def matched_type_inventories(removed_choices, added_choices, rows, canonical, k):
    missing = UNIVERSE - canonical
    forward = {x: tuple(y for y in sorted(missing) if HAMMING[x][y] == 1) for x in canonical}
    reverse = {x: tuple(y for y in sorted(canonical) if HAMMING[x][y] == 1) for x in missing}
    totals = counter_pair()
    per_chart = {chart_id(chart): Counter() for chart, _, _ in rows}
    comparisons = {}
    for removed, contribution in removed_choices.items():
        reachable = {tuple(sorted(candidate)) for candidate in product(*(forward[x] for x in removed))
                     if len(set(candidate)) == k}
        local = Counter(added_choices[added] for added in reachable)
        for addition, n in local.items():
            key = contribution, addition
            if key not in comparisons:
                comparisons[key] = compare_signatures(contribution, addition, rows)
            all_menu, anchored, scores = comparisons[key]
            add_totals(totals, (all_menu, anchored), n)
            for row, difference in zip(rows, scores):
                per_chart[chart_id(row[0])][score_category(difference)] += n

    replay_totals = counter_pair()
    replay_charts = {chart_id(chart): Counter() for chart, _, _ in rows}
    # Reverse the enumeration and rescore rebuilt inventories using base-5 slices.
    slices = axis_slices()
    masks = [(chart, slice_acceptance(chart, slices)) for chart, _, _ in rows]
    base_mask = as_mask(canonical)
    base_score = len(canonical) - k
    clear = {removed: base_mask ^ as_mask(removed) for removed in removed_choices}
    for added in added_choices:
        reachable = {tuple(sorted(candidate)) for candidate in product(*(reverse[x] for x in added))
                     if len(set(candidate)) == k}
        added_mask = as_mask(added)
        for removed in reachable:
            mask = clear[removed] | added_mask
            deltas = [(chart, popcount(mask & support) - base_score) for chart, support in masks]
            add_totals(replay_totals, (score_category(max((delta for _, delta in deltas), default=-1)),
                                       score_category(max((delta for chart, delta in deltas
                                                           if chart[0][0] == 0), default=-1))), 1)
            for chart, delta in deltas:
                replay_charts[chart_id(chart)][score_category(delta)] += 1
    assert totals == replay_totals and per_chart == replay_charts
    return totals, per_chart


def type_inventory_results(observed, accepted, primary):
    result = {}
    for k in (1, 2, 3):
        rows = chart_rows(accepted, observed, 2 * k)
        removal_groups, empty = effect_groups(observed, rows, observed=True)
        addition_groups, _ = effect_groups(UNIVERSE - observed, rows, observed=False)
        removal_profiles = grouped_signatures(removal_groups, empty, k)
        addition_profiles = grouped_signatures(addition_groups, empty, k)
        exact_removal, removals = literal_signatures(observed, rows, True, k)
        exact_addition, additions = literal_signatures(UNIVERSE - observed, rows, False, k)
        assert (removal_profiles, addition_profiles) == (exact_removal, exact_addition)
        uniform, uniform_chart_counts = total_from_signatures(removal_profiles, addition_profiles, rows)
        physical, physical_chart_counts = matched_type_inventories(removals, additions, rows, observed, k)
        for chart, counts in uniform_chart_counts.items():
            minima = primary[chart]["minima"]
            for criterion, total in (("at_least_tie", counts["shares_best"] + counts["beaten"]),
                                     ("strict_win", counts["beaten"]), ("exact_tie", counts["shares_best"])):
                if minima[criterion]["size"] == k:
                    assert total == minima[criterion]["inventory_count"]
                if minima[criterion]["size"] > k:
                    assert total == 0
        uniform_n = comb(len(observed), k) * comb(len(UNIVERSE - observed), k)
        physical_n = sum(physical["all"].values())
        assert all(sum(counts.values()) == uniform_n for counts in uniform.values())
        assert all(sum(counts.values()) == physical_n for counts in physical.values())
        assert 0 < physical_n <= uniform_n
        result[k] = dict(pruned_candidates=len(rows), uniform=dict(denominator=uniform_n, menus=uniform,
                                                                  charts=uniform_chart_counts),
                         paired_pupils=dict(denominator=physical_n, menus=physical, charts=physical_chart_counts))
        print(json.dumps({"type_radius": k, "uniform": uniform, "paired_pupils": physical}), flush=True)
    return result


def check_relabel_plant(accepted, canonical):
    chart = ((0, 2, 3, 4, 1), (2, 0, 1))
    raw_map = forward_map(chart)
    inverse = {y: x for x, y in enumerate(raw_map)}
    recoded = accepted[chart]
    assert recoded == {inverse[x] for x in canonical}
    assert all(HAMMING[x][y] == HAMMING[inverse[x]][inverse[y]] for x, y in product(range(125), repeat=2))
    counts = []
    for reference, observed in ((IDENTITY, canonical), (chart, recoded)):
        rows = chart_rows(accepted, observed, 2)
        _, removals = literal_signatures(observed, rows, True, 1)
        _, additions = literal_signatures(UNIVERSE - observed, rows, False, 1)
        physical, _ = matched_type_inventories(removals, additions, rows, observed, 1)
        winners = [name for name, support in accepted.items() if support == observed]
        assert winners == [reference]
        counts.append(physical)
    assert counts[0] == counts[1]
    assert counts[0]["all"]["shares_best"] == 2 and counts[0]["center_anchored"]["shares_best"] == 0
    return {"radius_one_relabel": counts[0], "hamming_matrix_cells_replayed": 125 * 125}


def check_tiny_matchings():
    left = (0, 1, 5, 6)
    right = (2, 7, 25, 30, 31)
    checked = 0
    for k in (1, 2, 3):
        for removed, added in product(combinations(left, k), combinations(right, k)):
            adjacent = [{y for y in added if HAMMING[x][y] == 1} for x in removed]
            via_matching = any(len(set(matched)) == k for matched in product(*adjacent))
            hall = all(len(set().union(*subset)) >= n for n in range(1, k + 1)
                       for subset in combinations(adjacent, n))
            assert via_matching == hall
            checked += 1
    return checked


def occurrence_outcomes(counts, accepted, minima):
    candidate_charts = [chart for chart in accepted if chart_id(chart) in minima
                        and minima[chart_id(chart)]["at_least_tie"] <= 3]
    rare_adverse = {x for chart in candidate_charts for x in TARGET - accepted[chart] if counts[x] <= 3}
    assert not rare_adverse, "The independent no-extinction replay needs a rare-type extension for these data."
    favorable = sorted(set.union(*(set(accepted[chart] - TARGET) for chart in candidate_charts)))
    target_bits = {value: 1 << idx for idx, value in enumerate(favorable)}
    required_bits = {chart: sum(target_bits[x] for x in accepted[chart] - TARGET) for chart in candidate_charts}
    assert all(minima[chart_id(chart)]["strict_win"] > 3 for chart in candidate_charts)
    dp = [Counter() for _ in range(4)]
    dp[0][0] = 1
    for source, frequency in sorted(counts.items()):
        local = [Counter() for _ in range(4)]
        for dest, distance in enumerate(HAMMING[source]):
            local[distance][target_bits.get(dest, 0)] += 1
        assert [sum(counter.values()) for counter in local] == [1, 12, 48, 64]
        for _ in range(frequency):
            new = [Counter() for _ in range(4)]
            for used, types in enumerate(dp):
                for seen, ways in types.items():
                    for extra in range(4 - used):
                        for arrived, choices in local[extra].items():
                            new[used + extra][seen | arrived] += ways * choices
            dp = new
    expected_denominators = [comb(3 * sum(counts.values()), k) * 4**k for k in range(4)]
    assert [sum(counter.values()) for counter in dp] == expected_denominators
    result = {}
    for menu in ("all", "center_anchored"):
        eligible = {chart: needed for chart, needed in required_bits.items()
                    if menu == "all" or chart[0][0] == 0}
        rows = []
        for k, counter in enumerate(dp):
            shares_best = sum(n for seen, n in counter.items() if any(seen & needed == needed for needed in eligible.values()))
            rows.append(dict(denominator=expected_denominators[k], shares_best=shares_best,
                             unique=expected_denominators[k] - shares_best, beaten=0))
        independent = event_union_by_exclusion(counts, eligible, favorable)
        assert [row["shares_best"] for row in rows] == independent
        result[menu] = dict(charts={chart_id(chart): [x for x in favorable if target_bits[x] & mask]
                                  for chart, mask in eligible.items()}, counts=rows)
    return result


def event_union_by_exclusion(counts, requirements, favorable):
    """Independent polynomial coefficient counts for every required target set."""
    def avoiding(forbidden):
        coefficient = [1, 0, 0, 0]
        for source, frequency in sorted(counts.items()):
            term = [1, 12, 48, 64]
            for dest in forbidden:
                distance = sum(x != y for x, y in zip(divide_digits(source), divide_digits(dest)))
                term[distance] -= 1
            for _ in range(frequency):
                coefficient = [sum(term[j] * coefficient[k - j] for j in range(k + 1)) for k in range(4)]
        return coefficient

    total = [0] * 4
    for n in range(1, len(requirements) + 1):
        sign = (-1) ** (n - 1)
        for selection in combinations(requirements.values(), n):
            union = 0
            for event in selection:
                union |= event
            needed = [x for idx, x in enumerate(favorable) if union & (1 << idx)]
            for q in range(len(needed) + 1):
                for forbidden in combinations(needed, q):
                    for k, coeff in enumerate(avoiding(forbidden)):
                        total[k] += sign * (-1) ** q * coeff
    return total


def divide_digits(rank):
    leading, tail = divmod(rank, 25)
    middle, trailing = divmod(tail, 5)
    return leading, middle, trailing


def main():
    accepted = {chart: acceptance(forward_map(chart)) for chart in chart_catalogue()}
    tiny = check_tiny_matchings()
    relabel = check_relabel_plant(accepted, TARGET)
    counts, events, hashes = load_eyes()
    observed = frozenset(counts["pooled"])
    assert observed == TARGET
    output = ROOT / "results/work/W189"
    primary = json.loads((output / "chart_distances_0.json").read_bytes())["charts"]
    costs = json.loads((output / "occurrence_radius.json").read_bytes())["occurrence_minima"]["pooled_variable"]
    type_counts = type_inventory_results(observed, accepted, primary)
    occurrence_counts = occurrence_outcomes(counts["pooled"], accepted, costs)
    report = dict(inputs_sha256=hashes, trigrams=len(events), tiny_matching_controls=tiny, full_relabel=relabel,
                  type_replacements=type_counts, occurrence_pupil_edits=occurrence_counts)
    (output / "error_controls.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(occurrence_counts))


if __name__ == "__main__":
    assert __debug__
    main()
