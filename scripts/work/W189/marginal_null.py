"""Exact chart nulls conditioned on distinct-type inventory marginals."""

import json
from collections import Counter
from itertools import combinations, product
from math import comb

from chart_support import (DIGITS, MENUS, ROOT, TARGET, acceptance, axis_slices, chart_catalogue,
                           chart_id, forward_map, load_eyes, menu_members, slice_acceptance)


COHORTS = ("leading", "leading_center", "leading_middle", "leading_middle_center", "all_positions")
LOW_COUNTS = bytes(bin(x).count("1") for x in range(1 << 13))


def pop25(mask):
    return LOW_COUNTS[mask & 8191] + LOW_COUNTS[mask >> 13]


def marginals(observed):
    axes = tuple(tuple(sum(DIGITS[x][axis] == digit for x in observed) for digit in range(5)) for axis in range(3))
    centers = tuple(sum(DIGITS[x].count(0) == count for x in observed) for count in range(4))
    return axes, centers


def enrol(selected_middles, columns, centers, true_middle, true_columns, true_centers):
    labels = ["leading"]
    same_middle, same_center = selected_middles == true_middle, centers == true_centers
    if same_center:
        labels.append("leading_center")
    if same_middle:
        labels.append("leading_middle")
        if same_center:
            labels.append("leading_middle_center")
        if columns == true_columns:
            labels.append("all_positions")
    return labels


def catalogue_for_slice(accepted, forced, start, needed, menus):
    width = 25
    slice_mask = (1 << width) - 1
    catalogue = {}
    for menu, members in menus.items():
        base_scores = [(chart, len(forced & accepted[chart])) for chart in members]
        floor = sorted((score for _, score in base_scores), reverse=True)[1]
        entries = []
        for chart, base in base_scores:
            local = (slice_acceptance(chart, axis_slices()) >> start) & slice_mask
            if base + min(needed, pop25(local)) >= floor:
                entries.append((chart, base, local))
        catalogue[menu] = (floor, entries)
    return catalogue


def best_and_margin(scores, trusted_floor):
    first = second = trusted_floor
    for score in scores:
        if score >= first:
            first, second = score, first
        elif score > second:
            second = score
    return first, first - second


def blank_histograms():
    return {cohort: {menu: Counter() for menu in MENUS} for cohort in COHORTS}


def enumerate_linear(needed, targets, catalogue):
    true_middle, true_columns, true_centers = targets
    histograms = blank_histograms()
    row_masks = tuple(31 << (5 * digit) for digit in range(5))
    col_masks = tuple(sum(1 << (5 * row + digit) for row in range(5)) for digit in range(5))
    one_center = row_masks[0] ^ col_masks[0]
    for selected in combinations(range(25), needed):
        mask = sum(1 << x for x in selected)
        middles = tuple(pop25(mask & bits) for bits in row_masks)
        columns = tuple(pop25(mask & bits) for bits in col_masks) if middles == true_middle else None
        centers = pop25(mask & one_center), mask & 1
        labels = enrol(middles, columns, centers, true_middle, true_columns, true_centers)
        for menu, (floor, candidates) in catalogue.items():
            summary = best_and_margin((base + pop25(mask & cells) for _, base, cells in candidates), floor)
            for label in labels:
                histograms[label][menu][summary] += 1
    return histograms


def enumerate_rows(needed, targets, catalogue):
    true_middle, true_columns, true_centers = targets
    histograms = blank_histograms()
    by_count = [tuple(mask for mask in range(32) if pop25(mask) == n) for n in range(6)]
    tables = {}
    for menu, (floor, candidates) in catalogue.items():
        entries = [(base, tuple(tuple(pop25(mask & (cells >> (5 * row))) for mask in range(32))
                                for row in range(5))) for _, base, cells in candidates]
        tables[menu] = floor, entries
    for row_counts in product(range(6), repeat=5):
        if sum(row_counts) != needed:
            continue
        for rows in product(*(by_count[count] for count in row_counts)):
            centers = row_counts[0] - (rows[0] & 1) + sum(row & 1 for row in rows[1:]), rows[0] & 1
            cols = tuple(sum((row >> c) & 1 for row in rows) for c in range(5)) if row_counts == true_middle else None
            labels = enrol(row_counts, cols, centers, true_middle, true_columns, true_centers)
            a, b, c, d, e = rows
            for menu, (floor, entries) in tables.items():
                scores = sorted((base + first[a] + second[b] + third[c] + fourth[d] + fifth[e]
                                 for base, (first, second, third, fourth, fifth) in entries), reverse=True)
                first, second = max(floor, scores[0]), max(floor, scores[1])
                for label in labels:
                    histograms[label][menu][first, first - second] += 1
    return histograms


def direct_perfect_counts(accepted, axis_counts, center_counts, menus):
    perfect = {cohort: {menu: [] for menu in MENUS} for cohort in COHORTS}
    for menu, members in menus.items():
        for chart in members:
            axes, centers = marginals(accepted[chart])
            if axes[0] != axis_counts[0]:
                continue
            labels = enrol(axes[1], axes[2], centers, axis_counts[1], axis_counts[2], center_counts)
            for label in labels:
                perfect[label][menu].append(chart_id(chart))
    return perfect


def main():
    counts, events, hashes = load_eyes()
    observed = frozenset(counts["pooled"])
    assert observed == TARGET
    axes, centers = marginals(observed)
    full = [a for a, count in enumerate(axes[0]) if count == 25]
    partial = [a for a, count in enumerate(axes[0]) if count not in (0, 25)]
    assert len(full) == 3 and len(partial) == 1 and partial[0] != 0
    forced = frozenset(x for x, digits in enumerate(DIGITS) if digits[0] in full)
    start = partial[0] * 25
    needed = len(observed) - len(forced)
    base_axes, base_centers = marginals(forced)
    targets = tuple(tuple(x - y for x, y in zip(axes[i], base_axes[i])) for i in (1, 2))
    targets += (tuple(centers[i] - base_centers[i] for i in (1, 2)),)
    # The full middle row and remaining column quotas identify the partial slice.
    true_middle, true_columns, _ = targets
    full_rows = [b for b, count in enumerate(true_middle) if count == 5]
    partial_rows = [b for b, count in enumerate(true_middle) if count not in (0, 5)]
    assert len(partial_rows) == 1 and all(count - len(full_rows) in (0, 1) for count in true_columns)
    constructed = forced | {start + 5 * row + col for row in full_rows for col in range(5)}
    constructed |= {start + 5 * partial_rows[0] + col for col, n in enumerate(true_columns) if n > len(full_rows)}
    assert constructed == observed

    charts = chart_catalogue()
    accepted = {chart: acceptance(forward_map(chart)) for chart in charts}
    assert len(set(accepted.values())) == 720
    menus = menu_members(charts)
    catalogue = catalogue_for_slice(accepted, forced, start, needed, menus)
    linear = enumerate_linear(needed, targets, catalogue)
    alternate = enumerate_rows(needed, targets, catalogue)
    assert linear == alternate
    perfect = direct_perfect_counts(accepted, axes, centers, menus)
    primary = json.loads((ROOT / "results/work/W189/summary.json").read_bytes())["menus"]["pooled"]
    summaries = {}
    for label, per_menu in linear.items():
        summaries[label] = {}
        for menu, hist in per_menu.items():
            total = sum(hist.values())
            assert sum(n for (best, _), n in hist.items() if best == 83) == len(perfect[label][menu])
            if label == "leading":
                assert total == comb(25, needed)
            if label == "leading_middle":
                expected = 1
                for count in true_middle:
                    expected *= comb(5, count)
                assert total == expected
            if label == "all_positions":
                assert total == 1
            summaries[label][menu] = dict(denominator=total, all_fit_rank=len(perfect[label][menu]),
                                          margin_rank=sum(n for (_, gap), n in hist.items() if gap >= primary[menu]["margin"]),
                                          perfect_chart_ids=perfect[label][menu],
                                          histogram=[(best, gap, n) for (best, gap), n in sorted(hist.items())])
    report = dict(inputs_sha256=hashes, trigrams=len(events), marginals=axes, center_multiplicity=centers,
                  forced_types=len(forced), partial_quota=needed, remaining_middle=true_middle,
                  remaining_trailing=true_columns, chart_candidates={menu: len(entry[1]) for menu, entry in catalogue.items()},
                  score_floor={menu: entry[0] for menu, entry in catalogue.items()}, cohorts=summaries)
    output = ROOT / "results/work/W189/marginal_null.json"
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({label: {menu: {name: result[name] for name in ("denominator", "all_fit_rank", "margin_rank")}
                             for menu, result in menus.items()} for label, menus in summaries.items()}))


if __name__ == "__main__":
    assert __debug__
    main()
