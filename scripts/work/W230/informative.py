"""Maximize retained informative columns under a single track permutation."""

from collections import Counter
from itertools import combinations
from time import perf_counter

from column_chart import (
    COMPLETE, N, STARTS, WIDTH, column_rows, conditional_null, grade_case, rename_track_edges,
)
from screen import DRAWS, OPENING, atlas_lags, atlas_rows, eye_bodies, no_doubles, upper_tail, write_receipt
from shared_map import masked_shuffle, retained_cells

PAIRS = tuple(combinations(range(N), 2))
COORDINATES = tuple(combinations(STARTS, 2))


def packed_blocks(columns):
    profile = [tuple(sorted(Counter(column).values())) for column in columns]
    packed = [[0] * N for _ in range(N)]
    for i, j in PAIRS:
        sig = sum(1 << position for position, col in enumerate(columns) if col[i] == col[j])
        packed[i][j] = packed[j][i] = sig
    blocks = {}
    for s in STARTS:
        relative = s - OPENING
        traits = profile[relative:relative + WIDTH]
        edges = [[(value >> relative) & COMPLETE for value in row] for row in packed]
        distinct = len(set(zip(*columns[relative:relative + WIDTH])))
        blocks[s] = traits, edges, distinct
    return blocks


def possible(first, second):
    p, left, ld = first
    q, right, rd = second
    retained = [i for i, (a, b) in enumerate(zip(p, q)) if a == b and len(a) < N]
    discrete = sum(a == b and len(a) == N for a, b in zip(p, q))
    if min(ld, rd) < 7:
        return retained, discrete, False
    whole_mask = sum(1 << i for i in retained)
    possible_l = sum(bool(left[i][j] & whole_mask) for i, j in PAIRS)
    possible_r = sum(bool(right[i][j] & whole_mask) for i, j in PAIRS)
    return retained, discrete, min(possible_l, possible_r) >= 4


def optimum(first, second, floor):
    info, discrete, legal = possible(first, second)
    if not legal or len(info) < floor:
        return len(info), None
    _, left, _ = first
    _, right, _ = second
    for size in range(len(info), floor - 1, -1):
        for kept in combinations(info, size):
            mask = sum(1 << col for col in kept)
            if min(sum(bool(matrix[i][j] & mask) for i, j in PAIRS) for matrix in (left, right)) < 4:
                continue
            mapping = rename_track_edges(left, right, mask)
            if mapping is not None:
                return len(info), {"informative": size, "all_retained": size + discrete,
                                   "kept_collision_columns": kept, "mapping": mapping}
    return len(info), None


def scan(columns, lags, only_atlas=False):
    blocks = packed_blocks(columns)
    best = {"atlas": 0, "absent": 0}
    hist = {arm: Counter() for arm in best}
    winners = {arm: [] for arm in best}
    for s, t in COORDINATES:
        arm = "atlas" if t - s in lags else "absent"
        if only_atlas and arm != "atlas":
            continue
        floor = best[arm] + only_atlas
        bound, result = optimum(blocks[s], blocks[t], max(1, floor))
        hist[arm][bound] += 1
        if result is None:
            continue
        result["starts"] = [s, t]
        if result["informative"] > best[arm]:
            best[arm] = result["informative"]
            winners[arm] = [result]
        else:
            winners[arm].append(result)
    return best, hist, winners


def qualify():
    cases = []
    for case in range(24):
        (s, t), mapping, _, (shared, *_) = grade_case(case)
        blocks = packed_blocks(column_rows(shared))
        full, coupled = optimum(blocks[s], blocks[t], 1)
        assert coupled["informative"] == full
        assert coupled["mapping"] == mapping
        patched = [list(body) for body in shared]
        for col in range(4):
            dst = mapping[(col + 1) % N]
            where = t + col
            banned = {row[where] for row in patched} | set(patched[dst][where - 1:where + 2])
            patched[dst][where] = next(rank for rank in range(83) if rank not in banned)
        assert all(map(no_doubles, patched))
        blocks = packed_blocks(column_rows(patched))
        reduced, repaired = optimum(blocks[s], blocks[t], 1)
        assert full - 4 == reduced == repaired["informative"]
        _, left, _ = blocks[s]
        _, right, _ = blocks[t]
        retained = COMPLETE ^ 15
        assert all(not ((left[i][j] ^ right[mapping[i]][mapping[j]]) & retained) for i, j in PAIRS)
        cases.append({"starts": [s, t], "whole": full, "four_split": reduced,
                      "planted_mapping_selected_after_four_splits": repaired["mapping"] == mapping})
    return cases


def main():
    began = perf_counter()
    checked = qualify()
    catalogue = atlas_rows()
    lags = set(atlas_lags(catalogue))
    keep = retained_cells(catalogue)
    bodies = eye_bodies()
    columns = column_rows(bodies)
    best, hist, witnesses = scan(columns, lags)
    values = {"atlas_masked": [], "column_conditioned": []}
    for case in range(DRAWS):
        packet, _ = masked_shuffle(bodies, keep, case)
        for label, randomized in (("atlas_masked", column_rows(packet)),
                                  ("column_conditioned", conditional_null(columns, case))):
            scores, _, _ = scan(randomized, lags, only_atlas=True)
            values[label].append(scores["atlas"])
    tails = {arm: upper_tail(best["atlas"], null) for arm, null in values.items()}
    write_receipt("informative.json", {
        "qualification": checked, "max_informative": best, "profile_upper_bounds": hist,
        "witnesses": witnesses, "nulls": values, "tails": tails,
        "exploratory_bar_met": best["atlas"] >= 6 and all(tail["p"] <= .05 for tail in tails.values()),
        "elapsed_seconds": perf_counter() - began,
    })


if __name__ == "__main__":
    main()
