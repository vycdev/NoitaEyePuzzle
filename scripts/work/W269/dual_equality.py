"""Exact shuffle references preserving both canonical and row-local adjacency equalities."""
from __future__ import annotations

from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass
from itertools import accumulate, groupby
import json
from math import factorial, prod
import random
from time import perf_counter

import numpy as np

from matched import match_edges
from peer_gap import compare
from screen import (
    ARMS, CACHE, CASES, Layout, NAMES, PROPOSALS, REFERENCES, RESULTS, SEED, TOLERANCE,
    digest, load, name_of, plant, score, starts, write_json,
)


@dataclass
class Assignment:
    fixed: tuple[int, ...]
    labels: tuple[tuple[int, ...], tuple[int, ...]]
    multiplicity: int


@dataclass
class RowPlan:
    order: list[int]
    expected: tuple[bool, ...]
    singletons: tuple[list[int], list[int]]
    assignments: list[Assignment]
    cutoffs: list[int]


def legal(row: list[int], order: list[int], expected: tuple[bool, ...]) -> bool:
    return all(a != b for a, b in zip(row, row[1:])) and (
        tuple(row[a] == row[b] for a, b in zip(order, order[1:])) == expected)


def plan_row(source: list[int], masked: list[bool], first: bool) -> RowPlan:
    up = 1 if first else 0
    orientation = [int(i % 2 != up) for i in range(len(source))]
    order = list(range(up, len(source), 2)) + list(reversed(range(1 - up, len(source), 2)))
    expected = tuple(source[a] == source[b] for a, b in zip(order, order[1:]))
    assert legal(source, order, expected)
    budgets = [Counter(source[i] for i, side in enumerate(orientation)
                       if not masked[i] and side == track) for track in range(2)]
    fixed = [source[i] if masked[i] else -1 for i in range(len(source))]
    singletons = ([], [])
    repeated_runs = []
    for value, block in groupby(order, key=lambda i: source[i]):
        run = list(block)
        free = [i for i in run if not masked[i]]
        if len(run) == 1:
            if free:
                singletons[orientation[free[0]]].append(free[0])
        elif len(free) != len(run):
            for i in free:
                budgets[orientation[i]][value] -= 1
                fixed[i] = value
        else:
            required = [sum(orientation[i] == track for i in run) for track in range(2)]
            repeated_runs.append((run, required))
    assignments = []
    visits = 0

    def assign(run_number: int) -> None:
        nonlocal visits
        visits += 1
        if visits > 1_000_000:
            raise RuntimeError("row equality planning cap")
        if run_number == len(repeated_runs):
            labels = tuple(tuple(pool.elements()) for pool in budgets)
            assert all(len(values) == len(slots) for values, slots in zip(labels, singletons))
            multiplicity = prod(
                factorial(len(values)) // prod(factorial(n) for n in Counter(values).values())
                for values in labels)
            assignments.append(Assignment(tuple(fixed), labels, multiplicity))
            return
        run, required = repeated_runs[run_number]
        for value in sorted(budgets[0].keys() | budgets[1].keys()):
            if all(pool[value] >= n for pool, n in zip(budgets, required)):
                for i in run:
                    fixed[i] = value
                for pool, n in zip(budgets, required):
                    pool[value] -= n
                assign(run_number + 1)
                for pool, n in zip(budgets, required):
                    pool[value] += n

    assign(0)
    assert assignments
    return RowPlan(order, expected, singletons, assignments,
                   list(accumulate(row.multiplicity for row in assignments)))


def draw_row(plan: RowPlan, rng: random.Random) -> tuple[list[int], int]:
    for attempt in range(1, PROPOSALS + 1):
        chosen = bisect_right(plan.cutoffs, rng.randrange(plan.cutoffs[-1]))
        assignment = plan.assignments[chosen]
        word = list(assignment.fixed)
        for positions, labels in zip(plan.singletons, assignment.labels):
            permutation = list(labels)
            rng.shuffle(permutation)
            for i, value in zip(positions, permutation, strict=True):
                word[i] = value
        if legal(word, plan.order, plan.expected):
            return word, attempt
    raise RuntimeError("conditional row draw cap")


def panel_controls(layout: Layout, body: np.ndarray, rng: random.Random
                   ) -> tuple[np.ndarray, dict]:
    plans = [plan_row(body[row].tolist(), layout.masked[row].tolist(), i == 0)
             for i, row in enumerate(layout.rows)]
    batch = np.repeat(body[None, :], REFERENCES + 1, axis=0)
    costs = Counter({"panel_draws": 0, "row_draws": 0, "longest_row_draw": 0,
                     "longest_panel_draw": 0})
    for candidate in batch[1:]:
        for attempt in range(1, PROPOSALS + 1):
            costs["panel_draws"] += 1
            for row, plan in zip(layout.rows, plans):
                drawn, row_attempt = draw_row(plan, rng)
                candidate[row] = drawn
                costs["row_draws"] += row_attempt
                costs["longest_row_draw"] = max(costs["longest_row_draw"], row_attempt)
            if np.all(candidate[1:] != candidate[:-1]):
                break
        else:
            raise RuntimeError("conditional panel draw cap")
        costs["longest_panel_draw"] = max(costs["longest_panel_draw"], attempt)
    return batch, dict(costs)


def run() -> None:
    start = perf_counter()
    _, layouts = match_edges(load())
    eligible = [i for i, panel in enumerate(layouts) if min(map(len, panel.edges)) >= 20]
    assert len(eligible) == 6
    CACHE.mkdir(parents=True, exist_ok=True)
    pack_path = CACHE / "dual_equality_packets.npy"
    score_path = CACHE / "dual_equality_scores.npy"
    cases = 1 + len(ARMS) * CASES
    packets = np.lib.format.open_memmap(
        pack_path, "w+", dtype=np.uint8, shape=(
            cases, REFERENCES + 1, sum(len(panel.body) for panel in layouts)))
    measures = np.lib.format.open_memmap(
        score_path, "w+", dtype=float, shape=(cases, REFERENCES + 1, 2, len(NAMES), 2))
    case_records = []
    totals = {}
    costs = Counter()
    for arm, name in enumerate((*ARMS, "eye")):
        if arm == len(ARMS):
            qualified = (totals["wrong_step"]["target_calls"] >= 18
                         and totals["common"]["calls"] <= 2
                         and totals["alternative_source"]["calls"] <= 2)
            if not qualified:
                break
            targets = [-1]
        else:
            targets = starts(eligible, arm, CASES, stream=50)
        counts = Counter({"calls": 0, "target_calls": 0, "target_worst": 0, "same_worst": 0})
        for i, target in enumerate(targets):
            eye = name == "eye"
            case = 0 if eye else 3000 + i
            index = 0 if eye else 1 + arm * CASES + i
            if eye:
                bodies, settings = [panel.labels for panel in layouts], None
            else:
                bodies, settings = plant(layouts, arm, case, target)
            batches = []
            for p, (shape, word) in enumerate(zip(layouts, bodies)):
                a, b = np.random.SeedSequence([SEED, 51, arm, case, p]).generate_state(
                    2, dtype=np.uint64)
                rng = random.Random((int(a) << 64) | int(b))
                batch, work = panel_controls(shape, word, rng)
                batches.append(batch)
                for key, n in work.items():
                    costs[key] = max(costs[key], n) if key.startswith("longest") else costs[key] + n
            packets[index] = np.concatenate(batches, axis=1)
            values, exposures = score(batches, layouts)
            measures[index] = values
            compared = compare(values, exposures)
            record = {"arm": name, "case": case, "target": name_of(target), "settings": settings,
                      "comparison": compared}
            case_records.append(record)
            found_target = compared["winner"] == record["target"] and not eye
            flagged = compared["hits"]["gap"] is not None and compared["hits"]["gap"] <= 9
            counts.update(calls=flagged, target_calls=flagged and found_target,
                          target_worst=found_target, same_worst=compared["winner"] is not None)
        totals[name] = dict(counts)
    packets.flush()
    measures.flush()
    receipt = {"cases": case_records, "calibration": {a: totals[a] for a in ARMS},
               "qualified": qualified, "costs": dict(costs), "seconds": perf_counter() - start,
               "bulk": {path.name: {"bytes": path.stat().st_size, "sha256": digest(path)}
                        for path in (pack_path, score_path)}}
    if qualified:
        comparison = case_records[-1]["comparison"]
        eye_hits = comparison["hits"]["gap"]
        receipt["eye"] = comparison
        receipt["p"] = (1 + eye_hits) / (REFERENCES + 1) if eye_hits is not None else None
    write_json(RESULTS / "dual_equality.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key not in {"cases", "bulk"}},
                     sort_keys=True))


if __name__ == "__main__":
    run()
