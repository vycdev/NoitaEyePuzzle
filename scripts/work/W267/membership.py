"""W267 follow-up A: exact withdrawal certificate and matched label nulls."""

import json
import random
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations

from replay import ATLAS, NAMES, OUT, digest, eye_records, physical_bodies, sha, utc


def at(frames, cell):
    return frames[cell[0]][cell[1]]


def crossing(frames, edges, members):
    return [(a, b) for a, b in edges if (at(frames, a) in members) != (at(frames, b) in members)]


def minimum_cell_cut(edges, is_center):
    graph = defaultdict(set)
    for a, b in edges:
        if not is_center(a):
            a, b = b, a
        assert is_center(a) and not is_center(b)
        graph[a].add(b)
    matched_right = {}

    def augment(left, visited):
        for right in sorted(graph[left] - visited):
            if right in visited:
                continue
            visited.add(right)
            if right not in matched_right or augment(matched_right[right], visited):
                matched_right[right] = left
                return True
        return False

    for left in sorted(graph):
        augment(left, set())
    left_match = {left: right for right, left in matched_right.items()}
    visited_left = set(graph) - set(left_match)
    visited_right = set()
    stack = sorted(visited_left)
    while stack:
        left = stack.pop()
        for right in graph[left] - visited_right:
            if left_match.get(left) == right:
                continue
            visited_right.add(right)
            if right in matched_right and matched_right[right] not in visited_left:
                visited_left.add(matched_right[right])
                stack.append(matched_right[right])
    cut = (set(graph) - visited_left) | visited_right
    matching = sorted(left_match.items())
    return cut, matching


def verify_cut(edges, cover, matching):
    canonical = {frozenset(edge) for edge in edges}
    cells = [cell for pair in matching for cell in pair]
    assert len(set(cells)) == len(cells) == 2 * len(cover)
    assert {frozenset(edge) for edge in matching} <= canonical
    assert all(cover.intersection(edge) for edge in edges)


def tiny_cut_audit():
    rng = random.Random("W267/membership/tiny")
    count = 0
    for n in range(1, 6):
        for m in range(1, 6):
            universe = range(n + m)
            for _ in range(8):
                edges = [(x, y) for x in range(n) for y in range(n, n + m) if rng.random() < 0.4]
                cover, matching = minimum_cell_cut(edges, lambda x: x < n)
                verify_cut(edges, cover, matching)
                exhaustive = next(k for k in universe if any(all(a in cut or b in cut for a, b in edges)
                                                             for cut in combinations(universe, k)))
                assert exhaustive == len(cover)
                count += 1
    return count


def shuffle_profiles(strata, members):
    return [(tuple(group), len(set(group) & members)) for group in strata]


def expected_breaks(counts, profiles):
    index = {glyph: j for j, (group, _) in enumerate(profiles) for glyph in group}
    result = Fraction()
    for (x, y), multiplicity in counts.items():
        if x == y:
            continue
        i, j = index[x], index[y]
        a, b = len(profiles[i][0]), len(profiles[j][0])
        p, q = profiles[i][1], profiles[j][1]
        if i == j:
            result += multiplicity * Fraction(2 * p * (a - p), a * (a - 1))
        else:
            result += multiplicity * Fraction(p * (b - q) + q * (a - p), a * b)
    return result


def null(frames, edges, counts, profiles, seed, observed, cell_count=None):
    rng = random.Random(seed)
    results = []
    frequencies = Counter(glyph for body in frames for glyph in body)
    movements = []
    fixed_center = set(range(25))
    for _ in range(1999):
        members = {glyph for group, n in profiles for glyph in rng.sample(group, n)}
        assert len(members) == 25
        if cell_count is not None:
            assert sum(frequencies[glyph] for glyph in members) == cell_count
        score = sum(n for (x, y), n in counts.items() if (x in members) != (y in members))
        # Replay against physical positions instead of the compressed glyph-pair list.
        assert len(crossing(frames, edges, members)) == score
        results.append(score)
        movements.append(len(members - fixed_center))
    expectation = expected_breaks(counts, profiles)
    return {"seed": seed, "draws": len(results), "min": min(results), "max": max(results),
            "mean": sum(results) / len(results), "expected": float(expectation),
            "expected_fraction": str(expectation), "inclusive": 1 + sum(score <= observed for score in results),
            "ties": results.count(observed), "histogram": sorted(Counter(results).items()),
            "members_changed_minmax": [min(movements), max(movements)], "scores_sha256": digest(results)}


def expectation_audit():
    counts = {(0, 0): 2, (0, 1): 7, (1, 2): 5, (1, 3): 2, (2, 4): 3, (3, 4): 5}
    cases = 0
    for i in range(3):
        for j in range(4):
            profile = [((0, 1), i), ((2, 3, 4), j)]
            totals = []
            for p in combinations(profile[0][0], i):
                for q in combinations(profile[1][0], j):
                    members = set(p + q)
                    totals.append(sum(n for (x, y), n in counts.items() if (x in members) != (y in members)))
            assert Fraction(sum(totals), len(totals)) == expected_breaks(counts, profile)
            cases += 1
    return cases


def main():
    started, tick = utc(), time.monotonic()
    frames, pupils = physical_bodies()
    center = set(range(25))
    records = eye_records()
    distinct = sorted(set(tuple(sorted((a, b))) for _, a, b in records))
    mismatches = crossing(frames, distinct, center)
    physical_mismatches = {(a, b) for a, b in distinct if (pupils[a[0]][a[1]][-1] == 0) != (pupils[b[0]][b[1]][-1] == 0)}
    assert set(mismatches) == physical_mismatches
    cover, matching = minimum_cell_cut(mismatches, lambda pos: at(frames, pos) in center)
    verify_cut(mismatches, cover, matching)

    def describe(cell):
        panel, position = cell
        return NAMES[panel], position, at(frames, cell), *pupils[panel][position]

    leg_counts, first_witness = Counter(), {}
    for name, a, b in records:
        if tuple(sorted((a, b))) in physical_mismatches:
            leg_counts[name] += 1
            first_witness.setdefault(name, [describe(a), describe(b)])
    assert all(key.startswith("P") for key in leg_counts)
    surviving = {tuple(sorted((a, b))) for name, a, b in records if name not in leg_counts}
    assert surviving.isdisjoint(physical_mismatches)
    shape_counts = Counter(tuple(sorted((at(frames, a), at(frames, b)))) for a, b in distinct)
    frequency = Counter(glyph for body in frames for glyph in body)
    strata = defaultdict(list)
    for glyph in sorted(frequency):
        strata[frequency[glyph]].append(glyph)
    member_cells = sum(frequency[glyph] for glyph in center)
    profiles = shuffle_profiles([strata[n] for n in sorted(strata)], center)
    exact = len(mismatches)
    output = {"started": started, "atlas_sha256": sha(ATLAS), "raw_pairs": len(records), "unique_pairs": len(distinct),
              "member_body_cells": member_cells, "minimum_pair_withdrawals": exact,
              "minimum_cells_withdrawals": len(cover), "minimum_whole_leg_withdrawals": len(leg_counts),
              "crossings_by_leg": dict(leg_counts), "first_leg_witnesses": first_witness,
              "minimum_cell_cover": [describe(cell) for cell in sorted(cover)],
              "maximum_matching": [[describe(cell) for cell in pair] for pair in matching],
              "coverage_after_cover": sum(all(cell not in cover for cell in pair) for pair in distinct),
              "strata": [[n, len(group), count] for n, (group, count) in zip(sorted(strata), profiles)],
              "uniform_chart": null(frames, distinct, shape_counts, [(tuple(range(83)), 25)], 267214301, exact),
              "exact_frequency_chart": null(frames, distinct, shape_counts, profiles, 267214302, exact, member_cells),
              "tiny_minimum_checks": tiny_cut_audit(), "tiny_expectation_checks": expectation_audit(),
              "finished": utc(), "seconds": time.monotonic() - tick}
    (OUT / "membership.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items() if key.startswith("minimum_") and isinstance(value, int)}))


if __name__ == "__main__":
    main()
