"""An exact cancellation test for two charts with an arbitrary shared phase."""

from collections import Counter
from itertools import combinations, product
import json
from random import Random
from time import perf_counter

import geometry_control as geo
import replay
import screen

MOD = 83
PIVOTS = ((0, 6), (1, 7), (3, 4), (3, 8))
DRIFT_LIMIT = 4
HEAD_SIZE = 21
CONTROL_SEED = 299008304


def row_reduce(table, width):
    row = 0
    pivots = []
    for col in range(width):
        pivot = next((i for i in range(row, len(table)) if table[i][col]), None)
        if pivot is None:
            continue
        table[row], table[pivot] = table[pivot], table[row]
        inv = pow(table[row][col], -1, MOD)
        table[row] = [value * inv % MOD for value in table[row]]
        for k, other in enumerate(table):
            if k != row and other[col]:
                b = other[col]
                table[k] = [(x - b * y) % MOD for x, y in zip(other, table[row])]
        pivots.append(col)
        row += 1
    return pivots


def pivot_inverse():
    table = [[(pow(j, power, MOD) - pow(i, power, MOD)) % MOD for power in range(1, DRIFT_LIMIT + 1)]
             + [position == row for position in range(DRIFT_LIMIT)] for row, (i, j) in enumerate(PIVOTS)]
    pivots = row_reduce(table, DRIFT_LIMIT)
    assert pivots == list(range(DRIFT_LIMIT)), "shared head did not identify degree four"
    return [row[DRIFT_LIMIT:] for row in table]


def drift_terms(delta, inverse):
    rhs = [(delta[j] - delta[i]) % MOD for i, j in PIVOTS]
    return tuple(sum(a * b for a, b in zip(row, rhs)) % MOD for row in inverse)


def power_values(coefficients, i):
    return sum(a * pow(i, k, MOD) for k, a in enumerate(coefficients, start=1)) % MOD


def graph(nodes, edges):
    return geo.geometry.components_bfs(nodes, edges, MOD)


def linear_certificate(left, right, delta, max_degree):
    # Independently solve the joint chart and drift equations without using the
    # LL pivots or the fixed-drift weighted graph.
    left_nodes = [(0, c) for c in sorted(set(left))]
    right_nodes = [(1, c) for c in sorted(set(right))]
    nodes = left_nodes + right_nodes
    chart_index = {node: i for i, node in enumerate(nodes)}
    width = len(nodes) + max_degree
    equations = []
    for i, (a, b, d) in enumerate(zip(left, right, delta)):
        row = [0] * len(nodes)
        row[chart_index[0, a]] = MOD - 1
        row[chart_index[1, b]] = 1
        row.extend(pow(i, k, MOD) for k in range(1, max_degree + 1))
        equations.append(row + [d])
    pivots = row_reduce(equations, width)
    if any(row[-1] for row in equations[len(pivots):]):
        return "inconsistent_cycle"
    free = sorted(set(range(width)) - set(pivots))
    functions = {}
    for k in free:
        functions[k] = tuple(int(k == j) for j in free) + (0,)
    for rank, k in enumerate(pivots):
        functions[k] = tuple(-equations[rank][j] % MOD for j in free) + (equations[rank][-1],)
    drift_cols = range(len(nodes), width)
    assert all(not any(functions[k][:-1]) for k in drift_cols)
    for namespace in (left_nodes, right_nodes):
        if any(functions[chart_index[a]] == functions[chart_index[b]] for a, b in combinations(namespace, 2)):
            return "letter_collision"
    return "compatible"


def cross_chart(left, right, adjusted, delta, minimum_degree, cutoff):
    left_nodes = [(0, c) for c in sorted(set(left))]
    right_nodes = [(1, c) for c in sorted(set(right))]
    nodes = left_nodes + right_nodes
    edges = [((0, a), (1, b), d) for a, b, d in zip(left, right, adjusted)]
    if minimum_degree > cutoff:
        assert linear_certificate(left, right, delta, cutoff) == "inconsistent_cycle"
        return "drift_degree", None, None, 0
    inequalities = geo.inequality_pairs(left_nodes, "letter_collision") + geo.inequality_pairs(right_nodes, "letter_collision")
    status, chart, branches = geo.solve(nodes, edges, inequalities)
    check = linear_certificate(left, right, delta, cutoff)
    if status in ("inconsistent_cycle", "letter_collision"):
        assert status == check
    else:
        assert check == "compatible"
    return status, chart, graph(nodes, edges) if chart else None, branches


def exact_replay(sequences, observations, chart, drift):
    phase = []
    for i in range(max(map(len, sequences))):
        deduct = [(raw[i] - chart[leg, word[i]] - (power_values(drift, i) if leg else 0)) % MOD
                  for leg, (word, raw) in enumerate(zip(sequences, observations)) if i < len(word)]
        assert len(set(deduct)) == 1
        phase.append(deduct[0])
    inverse = [{v: c for (lane, c), v in chart.items() if lane == leg} for leg in range(2)]
    for leg, (source, raw) in enumerate(zip(sequences, observations)):
        assert len(inverse[leg]) == sum(lane == leg for lane, _ in chart)
        recovered = "".join(inverse[leg][(g - phase[i] - (power_values(drift, i) if leg else 0)) % MOD]
                            for i, g in enumerate(raw))
        assert recovered == source


def classify(words, observations, inverse, cutoff):
    delta = tuple((right - left) % MOD for left, right in zip(*observations))
    drift = drift_terms(delta, inverse)
    rank = max((i for i, a in enumerate(drift, start=1) if a), default=0)
    adjusted = tuple((d - power_values(drift, i)) % MOD for i, d in enumerate(delta))
    head = (words[0][:HEAD_SIZE], words[1][:HEAD_SIZE])
    assert all(head[0][i] == head[0][j] == head[1][i] == head[1][j] for i, j in PIVOTS)
    h_code, _, groups, h_branches = cross_chart(*head, adjusted[:HEAD_SIZE], delta[:HEAD_SIZE], rank, cutoff)
    forecasts = []
    if groups:
        for i, (a, b) in enumerate(zip(*words)):
            if i < HEAD_SIZE or (0, a) not in groups or (1, b) not in groups:
                continue
            root_a, at_a = groups[0, a]
            root_b, at_b = groups[1, b]
            if root_a == root_b:
                forced = (at_b - at_a + power_values(drift, i)) % MOD
                forecasts.append((i, forced, delta[i]))
    if h_code not in ("feasible", *geo.UNKNOWN):
        return rank, h_code, h_code, forecasts, h_branches
    code, chart, _, branches = cross_chart(*words, adjusted, delta, rank, cutoff)
    if chart is not None:
        exact_replay(words, observations, chart, drift)
        assert all(forced == actual for _, forced, actual in forecasts)
    return rank, h_code, code, forecasts, max(h_branches, branches)


def plant_controls(inverse):
    rng = Random(CONTROL_SEED)
    cases = []
    for degree, repeat in product(range(6), range(4)):
        spelling = screen.SPELLINGS[repeat % 2]
        order = screen.MIXED[repeat // 2]
        words = tuple(screen.HEADS[spelling][v] + screen.HOLDS[v] for v in order)
        drift = tuple([rng.randrange(MOD) for _ in range(degree - 1)] + [rng.randrange(1, MOD)]) if degree else ()
        chart = {}
        for leg, word in enumerate(words):
            alphabet = sorted(set(word))
            chart.update({(leg, c): g for c, g in zip(alphabet, rng.sample(range(MOD), len(alphabet)))})
        observations = [[], []]
        for i in range(max(map(len, words))):
            emit = [(leg, (chart[leg, word[i]] + leg * power_values(drift, i)) % MOD)
                    for leg, word in enumerate(words) if i < len(word)]
            forbidden = {(observations[leg][-1] - glyph) % MOD for leg, glyph in emit if i}
            phase = rng.choice([candidate for candidate in range(MOD) if candidate not in forbidden])
            for leg, glyph in emit:
                observations[leg].append((phase + glyph) % MOD)
        exact_replay(words, observations, chart, drift)
        frames = replay.reverse_build({"A": observations[0], "B": observations[1]})
        physical_read = tuple(tuple(replay.read_observed(x) for x in frames[leg][1:]) for leg in "AB")
        assert all(a != b for raw in physical_read for a, b in zip(raw, raw[1:]))
        assert all(tuple(x) == y for x, y in zip(observations, physical_read))
        fit = classify(words, physical_read, inverse, DRIFT_LIMIT)
        if degree <= DRIFT_LIMIT:
            assert fit[0] == degree and fit[1:3] == ("feasible", "feasible")
        wrong = None
        if degree <= DRIFT_LIMIT:
            observations[1][6] = (observations[1][6] + 1) % MOD
            wrong = classify(words, observations, inverse, DRIFT_LIMIT)
        cases.append({"degree": degree, "spelling": spelling, "order": order, "true": fit, "wrong": wrong})
    return {"seed": CONTROL_SEED, "cases": cases}


def target(inverse):
    atlas, bodies, frames = replay.physical.load_frames()
    records, counts = [], {mode: Counter() for mode in ("original", "widened")}
    max_branches = 0
    cells = 0
    for row, intervals in atlas.items():
        core_width = intervals[0][2] - intervals[0][1]
        for offset, spelling, order in product(range(core_width - HEAD_SIZE + 1), screen.SPELLINGS, screen.ORDERS):
            words = tuple(screen.HEADS[spelling][v] + screen.HOLDS[v] for v in order)
            if any(begin + offset + len(word) > len(bodies[panel])
                   for (panel, begin, _), word in zip(intervals, words)):
                continue
            observations = []
            for (panel, begin, _), word in zip(intervals, words):
                first, stop = begin + offset, begin + offset + len(word)
                raw = tuple(replay.read_observed(x) for x in frames[panel][first + 1:stop + 1])
                assert raw == bodies[panel][first:stop]
                observations.append(raw)
                cells += len(raw)
            minimum, head, full, forecasts, branches = classify(words, observations, inverse, DRIFT_LIMIT)
            max_branches = max(max_branches, branches)
            grouping = "mixed" if order in screen.MIXED else "same"
            for mode in ["widened"] + (["original"] if offset in (0, 4) else []):
                counts[mode][f"{grouping}_bounds"] += 1
                for degree in range(minimum, DRIFT_LIMIT + 1):
                    counts[mode][f"{grouping}_{degree}_head_{head}"] += 1
                    counts[mode][f"{grouping}_{degree}_full_{full}"] += 1
            records.append((row, offset, spelling, order, minimum, head, full, forecasts))
    return {"counts": counts, "physical_cells": cells, "max_branches": max_branches, "cases": records}


def main():
    started = perf_counter()
    inverse = pivot_inverse()
    controls = plant_controls(inverse)
    eyes = target(inverse)
    result = {"inverse_matrix": inverse, "controls": controls, "eyes": eyes, "wall_seconds": perf_counter() - started}
    (replay.OUT / "shared_phase.json").write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n")
    print({"cases": len(eyes["cases"]), "head_status": Counter(row[5] for row in eyes["cases"]),
           "full_status": Counter(row[6] for row in eyes["cases"]), "seconds": result["wall_seconds"],
           "deg5_results": [case["true"][2] for case in controls["cases"] if case["degree"] == 5],
           "mutation_results": Counter(case["wrong"][2] for case in controls["cases"] if case["wrong"])})


if __name__ == "__main__":
    main()
