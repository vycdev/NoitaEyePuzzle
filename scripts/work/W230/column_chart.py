"""Track registration with one common relabeling per aligned column."""

from collections import Counter
from itertools import combinations
from random import Random
from time import perf_counter

from screen import (
    DRAWS, LENGTHS, OPENING, ORDER, atlas_lags, atlas_rows, eye_bodies, no_doubles,
    splice, synthetic_row, upper_tail, write_receipt,
)
from shared_map import masked_shuffle, retained_cells

N = len(ORDER)
WIDTH = 25
COMPLETE = (1 << WIDTH) - 1
STARTS = range(OPENING, min(LENGTHS) - WIDTH + 1)


def colors(columns):
    profile = [tuple(sorted(Counter(column).values())) for column in columns]
    matrix = [[0] * N for _ in ORDER]
    pair_support = 0
    for i, j in combinations(range(N), 2):
        edge = sum(1 << position for position, col in enumerate(columns) if col[i] == col[j])
        matrix[i][j] = matrix[j][i] = edge
        pair_support |= edge
    return profile, matrix, pair_support, len(set(zip(*columns)))


def rename_track_edges(left, right, retained):
    def fingerprint(matrix, row):
        return tuple(sorted(val & retained for val in matrix[row]))

    left_fp = [fingerprint(left, row) for row in range(N)]
    right_fp = [fingerprint(right, row) for row in range(N)]
    if sorted(left_fp) != sorted(right_fp):
        return None
    options = [[j for j in range(N) if left_fp[i] == right_fp[j]] for i in range(N)]
    order = sorted(range(N), key=lambda row: len(options[row]))
    mapping = [-1] * N
    result = None

    def search(depth, occupied, moved):
        nonlocal result
        if moved + N - depth < 3:
            return False
        if depth == N:
            result = list(mapping)
            return True
        i = order[depth]
        for j in options[i]:
            if occupied & (1 << j):
                continue
            if any((left[i][k] ^ right[j][mapping[k]]) & retained for k in order[:depth]):
                continue
            mapping[i] = j
            if search(depth + 1, occupied | (1 << j), moved + (i != j)):
                return True
        return False

    search(0, 0, 0)
    return result


def informative(edges, collision_columns, retained):
    if bin(collision_columns & retained).count("1") < 6:
        return False
    return sum(bool(edges[i][j] & retained) for i, j in combinations(range(N), 2)) >= 4


def solve(first, second, limit):
    p, left, l_some, ld = first
    q, right, r_some, rd = second
    required = tuple(i for i, (a, b) in enumerate(zip(p, q)) if a != b)
    if len(required) > limit or min(ld, rd) < 7:
        return len(required), None
    other = [i for i in range(WIDTH) if i not in required]
    for count in range(len(required), limit + 1):
        for omitted in combinations(other, count - len(required)):
            deleted = sorted((*required, *omitted))
            retained = COMPLETE ^ sum(1 << col for col in deleted)
            if not (informative(left, l_some, retained) and informative(right, r_some, retained)):
                continue
            best = rename_track_edges(left, right, retained)
            if best is not None:
                return len(required), {"dropped": deleted, "mapping": best}
    return len(required), None


def column_rows(bodies):
    return tuple(zip(*(body[OPENING:min(LENGTHS)] for body in bodies)))


def score(columns, lags, limit, atlas_only=False):
    blocks = {s: colors(columns[s - OPENING:s - OPENING + WIDTH]) for s in STARTS}
    counts = {arm: Counter() for arm in ("atlas", "absent")}
    hits = {arm: [] for arm in counts}
    for s, t in combinations(STARTS, 2):
        arm = "atlas" if t - s in lags else "absent"
        if atlas_only and arm != "atlas":
            continue
        mismatch, chosen = solve(blocks[s], blocks[t], limit)
        counts[arm][f"profile_mismatches_{mismatch}"] += 1
        if chosen is not None:
            counts[arm][f"valid_drops_{len(chosen['dropped'])}"] += 1
            hits[arm].append({"starts": [s, t], **chosen})
    return counts, hits


def permutation_rows(columns, renamings):
    return tuple(tuple(col[pi[i]] for i in range(N)) for col, pi in zip(columns, renamings))


def grade_case(case):
    rng = Random(f"W230|column-chart|{case}")
    gap = (25, 40)[case % 2]
    s = rng.randrange(OPENING, min(LENGTHS) - WIDTH - gap + 1)
    t = s + gap
    mapping = rng.sample(range(N), N)  # target index -> source index
    while sum(i != j for i, j in enumerate(mapping)) < 3:
        mapping = rng.sample(range(N), N)
    base = []
    for position in range(WIDTH):
        values = list(range(N))
        if position < N:
            values[(position + 1) % N] = position
        elif position in (10, 12, 14, 17, 18, 19, 20, 21, 22):
            i, j = rng.sample(range(N), 2)
            values[j] = i
        base.append(values)
    random_layout = [rng.sample(range(N), N) for _ in range(WIDTH)]
    for attempt in range(1, 10_001):
        backdrop = tuple(synthetic_row(rng, length) for length in LENGTHS)
        left_values, right_values = [], []
        for values in base:
            first = rng.sample(range(83), N)
            second = rng.sample(range(83), N + 1)
            left_values.append(tuple(first[x] for x in values))
            right_values.append(tuple(second[x] for x in values))
        positive = permutation_rows(right_values, [mapping] * WIDTH)
        negative = permutation_rows(right_values, random_layout)
        perturbations = []
        for edits in range(1, 4):
            patched = list(positive)
            for col in range(edits):
                changed = list(patched[col])
                affected = mapping.index((col + 1) % N)
                changed[affected] = rng.choice([rank for rank in range(83) if rank not in changed])
                patched[col] = tuple(changed)
            perturbations.append(patched)
        packets = [splice(backdrop, tuple(zip(*left_values)), tuple(zip(*data)), s, t)
                   for data in (positive, negative, *perturbations)]
        if all(map(no_doubles, (body for packet in packets for body in packet))):
            inverse = [mapping.index(i) for i in range(N)]
            return (s, t), inverse, attempt, packets
    raise RuntimeError("Column-chart planting reached its proposal cap")


def nominate(packet, starts):
    s, t = starts
    first = colors(tuple(zip(*(body[s:s + WIDTH] for body in packet))))
    second = colors(tuple(zip(*(body[t:t + WIDTH] for body in packet))))
    return solve(first, second, 2)


def qualify():
    cases = []
    for case in range(24):
        starts, expected, attempts, packets = grade_case(case)
        answers = [nominate(packet, starts) for packet in packets]
        assert answers[0] == (0, {"dropped": [], "mapping": expected})
        assert answers[1] == (0, None)
        assert answers[2] == (1, {"dropped": [0], "mapping": expected})
        assert answers[3] == (2, {"dropped": [0, 1], "mapping": expected})
        assert answers[4] == (3, None)
        cases.append({"starts": starts, "mapping": expected, "attempts": attempts, "outcomes": answers})
    return cases


def conditional_null(columns, case):
    rng = Random(f"W230|column-partition|{case}")
    return permutation_rows(columns, [rng.sample(range(N), N) for _ in columns])


def main():
    began = perf_counter()
    controls = qualify()
    catalogue = atlas_rows()
    lags = set(atlas_lags(catalogue))
    bodies = eye_bodies()
    columns = column_rows(bodies)
    observed, hits = score(columns, lags, 2)
    mask = retained_cells(catalogue)
    null = {"atlas_masked": [], "column_conditioned": []}
    for case in range(DRAWS):
        shuffled, attempts = masked_shuffle(bodies, mask, case)
        totals, _ = score(column_rows(shuffled), lags, 0, atlas_only=True)
        null["atlas_masked"].append([totals["atlas"]["valid_drops_0"], attempts])
        totals, _ = score(conditional_null(columns, case), lags, 0, atlas_only=True)
        null["column_conditioned"].append([totals["atlas"]["valid_drops_0"]])
    found = observed["atlas"]["valid_drops_0"]
    tails = {arm: upper_tail(found, [row[0] for row in values]) for arm, values in null.items()}
    write_receipt("column_chart.json", {
        "qualification": controls, "eye": observed, "eye_hits": hits, "nulls": null, "tails": tails,
        "exploratory_bar_met": bool(found) and all(tail["p"] <= .05 for tail in tails.values()),
        "elapsed_seconds": perf_counter() - began,
    })


if __name__ == "__main__":
    main()
