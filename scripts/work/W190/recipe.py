"""Diagnose the missing April alternate-viewer tally without a factorial run."""

from __future__ import annotations

import itertools
import json
import math
from collections import Counter, defaultdict
from functools import lru_cache

from compare import (
    EXPECTED, PUBLIC_FIRST_ROW, PUBLIC_SLICES, count_windows, count_windows_by_gap,
    load_inputs, layout, ordered_values, select, viewer_totals, write_json,
)


def relation_windows(rows, cap):
    """Enumerate all equality edges with both endpoints in each window."""
    sites = defaultdict(list)
    for stream, row in enumerate(rows):
        equalities = []
        positions = defaultdict(list)
        for right, value in enumerate(row):
            equalities.extend((left, right) for left in positions[value] if right - left < cap)
            positions[value].append(right)
        for start in range(len(row)):
            edges = [(i - start, j - start) for i, j in equalities
                     if start <= i < j < start + cap]
            if not any(left == 0 for left, _ in edges):
                continue
            for width in range(2, min(cap, len(row) - start) + 1):
                if not any(right == width - 1 for _, right in edges):
                    continue
                links = tuple(sorted((i, j) for i, j in edges if j < width))
                if links[0][0] != 0:
                    continue
                sites[(width, links)].append((stream, start))
    return sites


def edge_key(width, links):
    root = {}
    for i, j in links:
        root.setdefault(i, i)
        root.setdefault(j, root[i])
    return alphabetize([root.get(index) for index in range(width)])


def alphabetize(roots):
    labels = {None: "."}
    for root in roots:
        if root not in labels:
            labels[root] = chr(64 + len(labels))
    return "".join(labels[root] for root in roots)


def compare_enumerators(rows, relation):
    # The independent relation scan goes to 42 for the cap-transcription audit.
    # The pinned 40-window portion must match all eligible windows, not just
    # signatures ultimately included in the display.
    eligible = {}
    for (width, links), occurrences in relation.items():
        if width <= 40:
            signature = edge_key(width, links)
            if "B" in signature:
                eligible[signature] = sorted(occurrences)
    assert eligible == count_windows(rows, (0,) * len(rows)).candidates
    assert eligible == count_windows_by_gap(rows, (0,) * len(rows)).candidates
    return len(eligible), sum(map(len, eligible.values()))


def binomial_coefficient(n, k):
    k = min(k, n-k)
    product = 1.0
    for i in range(1, k + 1):
        product *= (n - i + 1) / i
    return product


@lru_cache(maxsize=16384)
def source_float_score(population, alphabet, streams, signature, count):
    repeated = len(signature) - signature.count(".") - len(set(signature) - {"."})
    if count < 2 or repeated < 2:
        return 0.0
    trials = population - streams * len(signature)
    probability = 1 / alphabet**repeated
    result = 0.0
    for k in range(count, count + 30):
        previous = result
        result += binomial_coefficient(trials, k) * (1 - probability)**(trials-k) * probability**k
        if result == previous:
            break
    return -math.log10(result)


def report(rows, displayed):
    sizes = Counter(map(len, displayed.values()))
    alphabet = len(set(itertools.chain.from_iterable(rows)))
    population = sum(map(len, rows))
    score = sum(source_float_score(population, alphabet, len(rows), key, len(sites))
                for key, sites in displayed.items())
    return {"totals": (len(displayed), sum(map(len, displayed.values())), f"{score:.2f}"),
            "multiplicity": dict(sizes), "length": population, "n_streams": len(rows)}


def fixed_block_layout(values, tail):
    paths = []
    for row in values:
        halves = [[], []]
        for start in range(0, len(row), 26):
            strip = tuple(range(start, min(start + 26, len(row))))
            if len(strip) == 26:
                exchanged, reverse_d, reverse_u = False, False, True
            elif tail is None:
                continue
            else:
                exchanged, reverse_d, reverse_u = tail
            d, u = strip[int(exchanged)::2], strip[1 - int(exchanged)::2]
            halves[0].extend(d[::-1] if reverse_d else d)
            halves[1].extend(u[::-1] if reverse_u else u)
        paths.append(tuple(tuple(half) for half in halves))
    return paths


def split_rows(values, paths):
    return tuple(tuple(row[index] for index in half) for row, both in zip(values, paths)
                 for half in both)


def examples(rows):
    failed = []
    for (panel, half), expected in PUBLIC_FIRST_ROW.items():
        if rows[2 * panel + half][:len(expected)] != expected:
            failed.append((panel, half, 0, len(expected)))
    for panel, half, start, expected in PUBLIC_SLICES:
        if rows[2 * panel + half][start:start+len(expected)] != expected:
            failed.append((panel, half, start, len(expected)))
    return failed


def column_hits(rows):
    counts = Counter((i, v) for row in rows for i, v in enumerate(row))
    matches = [multiplicity for multiplicity in counts.values() if multiplicity > 1]
    return {
        "excess_occurrences": sum(g - 1 for g in matches),
        "positions_in_repeated_groups": sum(matches),
        "pairwise_matches": sum(math.comb(g, 2) for g in matches),
    }


def render_relation(relation):
    return {edge_key(width, links): sorted(occurrences) for (width, links), occurrences in relation.items()}


def transcript_display(candidates, cap, rule):
    selected = {}
    for key, sites in candidates.items():
        if len(key) > cap or len(sites) < 2:
            continue
        n_types = len(set(key) - {"."})
        n_links = len(key) - key.count(".") - n_types
        passed = n_links >= 2 if rule == "two_links" else n_types >= rule
        if passed:
            selected[key] = sites
    return selected


def near_keys(signature):
    # The pinned viewer leaves endpoint letters untouched. A deletion may
    # remove a whole internal group but cannot leave one member of a group.
    interior = [i for i in range(1, len(signature) - 1) if signature[i] != "."]
    counts = Counter(signature)
    for size in (1, 2):
        for removed in itertools.combinations(interior, size):
            removed_counts = Counter(signature[i] for i in removed)
            if any(counts[label] - change == 1 for label, change in removed_counts.items()):
                continue
            removed = set(removed)
            yield alphabetize([None if i in removed or value == "." else value
                               for i, value in enumerate(signature)])


def subpatterns(rows, candidates, shared):
    including_singletons = {
        key: sites for key, sites in candidates.items() if len(key) <= 40 and "B" in key and (
            shared or len(sites) == 1 or
            len({rows[panel][start:start + len(key)] for panel, start in sites}) > 1
        )
    }
    related = set()
    for key in including_singletons:
        for near in set(near_keys(key)) & including_singletons.keys():
            related.update((key, near))
    return {key: sites for key, sites in including_singletons.items()
            if len(sites) > 1 or key in related}


def controls():
    # The relation method must distinguish a triple from two separate pair
    # constraints. Turning on near variants may add individual singleton rows.
    relations = relation_windows(((1, 2, 1, 2), (3, 4, 3, 4), (5, 5, 5)), 40)
    keys = render_relation(relations)
    assert keys["ABAB"] == [(0, 0), (1, 0)]
    assert keys["AAA"] == [(2, 0)]
    rows = ((1, 2, 3, 3, 1, 2), (4, 5, 6, 7, 4, 5))
    keys = render_relation(relation_windows(rows, 40))
    added = subpatterns(rows, keys, True)
    assert added["ABCCAB"] == [(0, 0)]
    assert added["AB..AB"] == [(1, 0)]
    assert "ABCCAB" not in select(keys, rows, True)


def main():
    controls()
    panels, values, _, phys, _ = load_inputs()
    paths = layout(values, phys)
    standard = ordered_values(values, paths["S9"])
    alternate = ordered_values(values, paths["A18"])
    physical_row_lengths = [[sum(1 for _ in group) for _, group in itertools.groupby(
        panel["trigrams"], key=lambda triangle: triangle["row_pair"])]
        for panel in panels]
    assert fixed_block_layout(values, (False, False, True)) == phys
    cases = {"S9": standard, "A18": alternate}
    independent_counts = {}
    candidate_sets = {}
    for arm, rows in cases.items():
        relation = relation_windows(rows, 42)
        independent_counts[arm] = compare_enumerators(rows, relation)
        candidate_sets[arm] = render_relation(relation)

    column_rules = {arm: column_hits(rows) for arm, rows in cases.items()}
    column_compatible = [key for key, value in column_rules["S9"].items()
                         if value == 338 and column_rules["A18"][key] == 390]
    tail_cases = []
    for tail in [*itertools.product((False, True), repeat=3), None]:
        rows = split_rows(values, fixed_block_layout(values, tail))
        scan = count_windows(rows, (0,) * len(rows))
        selected = select(scan.candidates, rows, True)
        tally = report(rows, selected)
        assert tally["totals"] == viewer_totals(selected, scan.candidates, rows)
        failed = examples(rows)
        tail_cases.append({"tail": tail, "tally": tally, "failed_archive_examples": failed,
                           "compatible": not failed and tally["totals"] == EXPECTED["A18"]})

    transcript = []
    for cap, rule in itertools.product(range(38, 43), (1, 2, 3, "two_links")):
        totals = {arm: report(rows, transcript_display(candidate_sets[arm], cap, rule))
                  for arm, rows in cases.items()}
        transcript.append({"cap": cap, "repeat_rule": rule, "by_arm": totals,
                           "compatible": all(totals[arm]["totals"] == EXPECTED[arm]
                                             for arm in cases)})

    subpattern_cases = []
    for shared in (False, True):
        totals = {}
        for arm, rows in cases.items():
            candidates = candidate_sets[arm]
            selected = subpatterns(rows, candidates, shared)
            ordinary = select({key: sites for key, sites in candidates.items()
                               if len(key) <= 40 and "B" in key}, rows, shared)
            assert all(selected[key] == sites for key, sites in ordinary.items())
            assert all(len(sites) == 1 for key, sites in selected.items() if key not in ordinary)
            totals[arm] = report(rows, selected)
        subpattern_cases.append({"shared": shared, "by_arm": totals,
                                 "compatible": all(totals[arm]["totals"] == EXPECTED[arm]
                                                   for arm in cases)})

    data = {"row_pair_lengths": physical_row_lengths, "independent_counts": independent_counts,
            "column_rules": column_rules, "column_compatible": column_compatible, "tails": tail_cases,
            "thresholds": transcript, "subpatterns": subpattern_cases}
    write_json("recipe.json", data)
    print(json.dumps(data, sort_keys=True))


if __name__ == "__main__":
    main()
