"""Exhaust atlas splits by endpoint availability, independent of glyph labels."""

from array import array
from collections import Counter, defaultdict
from itertools import combinations
import time

import replay as audit
import periodic as primary
from chart_robustness import archived_rows

ROW_COUNT = 18
MENU = 1 << ROW_COUNT
ALL_ROWS = MENU - 1


def blocking_profiles(raw):
    membership = defaultdict(int)
    for row, links in raw.items():
        flag = 1 << (row - 1)
        for a, b in links:
            membership[a] |= flag
            membership[b] |= flag
    profiles = defaultdict(Counter)
    for a, b, _ in audit.registration(raw):
        allowed = ALL_ROWS ^ (membership[a] | membership[b])
        profiles[(a[0], b[0])][allowed] += 1
    return dict(profiles)


def count_by_submasks(profiles):
    values = array("H", [0]) * MENU
    for allowed, weight in profiles.items():
        chosen = allowed
        while chosen:
            values[chosen] += weight
            chosen = (chosen - 1) & allowed
        values[0] += weight
    return values


def count_by_subset_summation(profiles):
    # For complement k, sum every blocking-set frequency at subsets of k.
    values = [0] * MENU
    for allowed, weight in profiles.items():
        values[ALL_ROWS ^ allowed] += weight
    for shift in range(ROW_COUNT):
        stride = 1 << shift
        for start in range(0, MENU, stride * 2):
            for low in range(start, start+stride):
                values[low + stride] += values[low]
    return array("H", reversed(values))


def disjoint_groups(profiles):
    pairs = list(combinations(sorted(profiles), 2))
    return [(a, b) for a, b in pairs if len(set(a + b)) == 4]


def optimistic_scores(counts, groups):
    by_score = defaultdict(list)
    for chosen in range(1, ALL_ROWS):
        score = max(min(counts[a][chosen], counts[b][chosen]) for a, b in groups)
        by_score[score].append(chosen)
    return dict(by_score)


def by_phase(raw, period):
    return [sorted({tuple(sorted((a[1] % period, b[1] % period)))
                    for a, b in raw[row] if (a[1] - b[1]) % period})
            for row in range(1, ROW_COUNT+1)]


def full_training_rank(phase_edges, period, mask):
    graph = primary.Components(period)
    rank = 0
    for i, edges in enumerate(phase_edges):
        if not mask & (1 << i):
            continue
        for a, b in edges:
            if graph.join(a, b):
                rank += 1
                if rank == period-1:
                    return True
    return False


def literal_witness(raw, mask, period, expected, groups):
    enrolled = [row for row in raw if mask & (1 << (row - 1))]
    train = {row: raw[row] for row in enrolled}
    pairs = audit.registration(train)
    excluded = {cell for a, b, _ in pairs for cell in (a, b)}
    held = audit.registration({row: [(a, b) for a, b in links if a not in excluded and b not in excluded]
                               for row, links in raw.items() if row not in enrolled})
    counts = Counter((a[0], b[0]) for a, b, _ in held)
    score = max(min(counts[a], counts[b]) for a, b in groups)
    assert score == expected
    basis = audit.Elimination()
    for a, b, _ in pairs:
        _, error = basis.add(audit.coefficients(a[1] % period, b[1] % period), 0)
        assert not error
    if len(basis.rows) != period - 1:
        return None
    tied = [(list(a), list(b), counts[a], counts[b]) for a, b in groups if min(counts[a], counts[b]) == score]
    group_counts = {audit.PANELS[a] + "/" + audit.PANELS[b]: count for (a, b), count in sorted(counts.items())}
    named = [[[audit.PANELS[i] for i in a], [audit.PANELS[i] for i in b], n, m]
             for a, b, n, m in tied]
    return {
        "train_rows": enrolled, "phase_rank": len(basis.rows), "training_pairs": len(pairs),
        "held_pairs": len(held), "held_counts": group_counts, "best_disjoint_groups": named,
        "max_min": score,
    }


def optimum(raw, period, scores, groups):
    steps = 0
    phase_edges = by_phase(raw, period)
    for score in sorted(scores, reverse=True):
        for chosen in scores[score]:
            expected_full_rank = full_training_rank(phase_edges, period, chosen)
            replayed = literal_witness(raw, chosen, period, score, groups)
            assert expected_full_rank == bool(replayed)
            steps += 1
            if replayed:
                return {**replayed, "rank_checks_to_optimum": steps, "mask": chosen,
                        "strong_floor_met": score >= 12}
    return {"rank_checks_to_optimum": steps, "strong_floor_met": False, "mask": None}


def run():
    began = time.monotonic()
    raw = audit.passages()
    repaired, _, _ = archived_rows(raw)
    results = {}
    for geometry, catalogue in (("raw", raw), ("repaired", repaired)):
        started = time.monotonic()
        profiles = blocking_profiles(catalogue)
        counts = {}
        for group, profile in sorted(profiles.items()):
            counted = count_by_submasks(profile)
            assert counted == count_by_subset_summation(profile)
            counts[group] = counted
        groups = disjoint_groups(profiles)
        scores = optimistic_scores(counts, groups)
        assert sum(map(len, scores.values())) == MENU - 2
        witnesses = {p: optimum(catalogue, p, scores, groups) for p in primary.PERIODS}
        results[geometry] = {
            "optimistic_upper_bound": max(scores),
            "optimistic_feasible_masks_at_12_each": sum(len(values) for score, values in scores.items()
                                                       if score >= 12),
            "candidate_masks": MENU - 2,
            "disjoint_group_pairs": len(groups), "count_cells_replayed": len(counts) * MENU,
            "periods": witnesses, "elapsed_seconds": time.monotonic() - started,
        }
    primary.save("exposure", {
        "geometries": results, "elapsed_seconds": time.monotonic() - began, "finished": primary.utc(),
    })
    for name, result in results.items():
        print(name, result)


if __name__ == "__main__":
    run()
