"""Recheck partial registration after conditioning on literal same-clock runs."""

import json
from collections import Counter
from itertools import combinations, groupby
from random import Random
from time import perf_counter

from column_chart_replay import TRACKS, build_blocks, extract, graph_column
from informative import COORDINATES, optimum, packed_blocks
from informative_replay import passes_threshold
from replay import independent_atlas, physical_bodies
from screen import DRAWS, OPENING, ORDER, OUTPUT, WIDTH, draw_body, upper_tail, write_receipt


def nuisance_runs(bodies):
    observed = []
    for i, j in combinations(TRACKS, 2):
        bound = min(len(bodies[i]), len(bodies[j]))
        for equal, ticks in groupby(range(OPENING, bound), key=lambda k: bodies[i][k] == bodies[j][k]):
            if not equal:
                continue
            span = list(ticks)
            if len(span) >= 3:
                observed.append((i, j, span[0], span[-1] + 1))
    return observed


def independent_runs(bodies):
    found = []
    for i, j in combinations(TRACKS, 2):
        low = None
        end = min(len(bodies[i]), len(bodies[j]))
        for k in range(end, OPENING - 1, -1):
            if k < end and bodies[i][k] == bodies[j][k]:
                low = k if low is None else low
            else:
                if low is not None and low - k >= 3:
                    found.append((i, j, k + 1, low + 1))
                low = None
        if low is not None and low - OPENING + 1 >= 3:
            found.append((i, j, OPENING, low + 1))
    return sorted(found)


def keep_masks(catalogue, runs):
    keep = {name: set(range(OPENING)) for name in ORDER}
    for _, first, s, u, second, t, v in catalogue:
        keep[first].update(range(s, u))
        keep[second].update(range(t, v))
    clock = {}
    for i, j, s, t in runs:
        for col in range(s, t):
            if col not in clock:
                clock[col] = set()
            clock[col].update((i, j))
            keep[ORDER[i]].add(col)
            keep[ORDER[j]].add(col)
    return tuple(keep[name] for name in ORDER), clock


def conditional_column(columns, clock, case):
    rng = Random(f"W230|repeat-conditioned-column|{case}")
    sample = []
    for tick, column in enumerate(columns, OPENING):
        movable = [j for j in TRACKS if j not in clock.get(tick, ())]
        moved = [column[j] for j in movable]
        rng.shuffle(moved)
        current = list(column)
        for j, glyph in zip(movable, moved):
            current[j] = glyph
        assert graph_column(current)[0] == graph_column(column)[0]
        assert all(current[j] == column[j] for j in clock.get(tick, ()))
        sample.append(tuple(current))
    return sample


def conditional_histogram(bodies, masks, case):
    rng = Random(f"W230|repeat-conditioned-histogram|{case}")
    sample = []
    attempts = []
    for body, fixed in zip(bodies, masks):
        movable = [j for j in range(len(body)) if j not in fixed]
        drawn, count = draw_body(body, movable, [body[j] for j in movable], rng)
        assert sorted(drawn) == sorted(body) and all(drawn[j] == body[j] for j in fixed)
        sample.append(drawn)
        attempts.append(count)
    return extract(sample), attempts


def eligible_columns(left, right, exclude):
    _, a, _ = left
    _, b, _ = right
    # Unequal tags on the two sides ensure an omitted comparison is never eligible.
    prop_a, prop_b = left[0][:], right[0][:]
    for position in exclude:
        prop_a[position] = ("omitted_source",)
        prop_b[position] = ("omitted_destination",)
    return (prop_a, a, left[2]), (prop_b, b, right[2])


def excluded(s, t, clock):
    return {col for col in range(WIDTH) if s + col in clock or t + col in clock}


def raw_pairs(first, second):
    a, d_l = first
    b, d_r = second
    if min(d_l, d_r) < 7:
        return []
    return [(col, lhs[1], rhs[1]) for col, (lhs, rhs) in enumerate(zip(a, b))
            if lhs[0] == rhs[0] and lhs[1]]


def score_from_subsets(columns, pairs, clock):
    packed = packed_blocks(columns)
    best = 0
    winners = []
    for s, t in pairs:
        omit = excluded(s, t, clock)
        left, right = eligible_columns(packed[s], packed[t], omit)
        _, match = optimum(left, right, max(best, 1))
        if match is None:
            continue
        if match["informative"] > best:
            best, winners = match["informative"], []
        winners.append({"starts": [s, t], **match})
    return best, winners


def threshold(columns, pairs, clock, complete_goal, masked_goal):
    blocks = build_blocks(columns)
    packed = None
    found = [None, None]
    for s, t in pairs:
        ordinary = raw_pairs(blocks[s], blocks[t])
        if found[0] is None and len(ordinary) >= complete_goal and passes_threshold(ordinary, complete_goal):
            found[0] = [s, t]
        if masked_goal > 0 and found[1] is None:
            omit = excluded(s, t, clock)
            surviving = [relation for relation in ordinary if relation[0] not in omit]
            if len(surviving) >= masked_goal and passes_threshold(surviving, masked_goal):
                found[1] = [s, t]
        if all(found):
            break
    for where, goal, preserve in zip(found, (complete_goal, masked_goal), ({}, clock)):
        if where is not None:
            if packed is None:
                packed = packed_blocks(columns)
            s, t = where
            left, right = eligible_columns(packed[s], packed[t], excluded(s, t, preserve))
            _, check = optimum(left, right, goal)
            assert check is not None and check["informative"] >= goal
    return found


def witness_digest(receipt, clock):
    unique = Counter()
    for row in receipt["witnesses"]["atlas"]:
        s, t = row["starts"]
        align = tuple((s + p, t + p) for p in row["kept_collision_columns"])
        unique[align] += 1
    return [{"absolute_alignments": alignment, "start_pairs": size,
             "touching_a_repeat": [pair for pair in alignment if any(col in clock for col in pair)]}
            for alignment, size in sorted(unique.items())]


def main():
    began = perf_counter()
    original = json.loads((OUTPUT / "informative.json").read_text())
    bodies = physical_bodies()
    columns = extract(bodies)
    catalogue = independent_atlas()
    lags = {abs(s - t) for _, _, s, _, _, t, _ in catalogue}
    targets = [(s, t) for s, t in COORDINATES if t - s in lags]
    others = [(s, t) for s, t in COORDINATES if t - s not in lags]
    runs = nuisance_runs(bodies)
    assert sorted(runs) == independent_runs(bodies)
    keep, clock = keep_masks(catalogue, runs)
    complete = original["max_informative"]["atlas"]
    masked, winners = score_from_subsets(columns, targets, clock)
    absent, _ = score_from_subsets(columns, others, clock)
    full_witness, masked_witness = threshold(columns, targets, clock, complete, masked)
    assert full_witness is not None and bool(masked_witness) == bool(masked)
    assert threshold(columns, targets, clock, complete + 1, masked + 1) == [None, None]
    null = {"histogram": [], "column": []}
    for case in range(DRAWS):
        drawn, attempts = conditional_histogram(bodies, keep, case)
        one = threshold(drawn, targets, clock, complete, masked)
        two = threshold(conditional_column(columns, clock, case), targets, clock, complete, masked)
        null["histogram"].append([one, attempts])
        null["column"].append([two])
    explanations = witness_digest(original, clock)
    tails = {}
    for i, mode in enumerate(("complete", "masked")):
        observed = (complete, masked)[i]
        tails[mode] = {label: upper_tail(1, [int(observed == 0 or bool(item[0][i])) for item in values])
                       for label, values in null.items()}
    write_receipt("repeat_conditioned.json", {
        "runs": [[ORDER[i], ORDER[j], s, t] for i, j, s, t in runs],
        "marked_clock_columns": sorted(clock), "full_score_atlas": complete,
        "masked_score_atlas": masked, "masked_score_absent": absent, "masked_winners": winners,
        "full_witnesses_collapsed": explanations, "nulls": null, "tails": tails,
        "exploratory_bar_met": any(score >= 6 and all(item["p"] <= .025 for item in tails[mode].values())
                                   for score, mode in ((complete, "complete"), (masked, "masked"))),
        "elapsed_seconds": perf_counter() - began,
    })


if __name__ == "__main__":
    main()
