"""Minimum contextual disagreement and exact assignment certificates."""

import itertools
import random
from collections import Counter, defaultdict


def minimum_assignment(cost):
    """Return column choices and dual potentials for a rectangular assignment."""
    rows = len(cost)
    if not rows:
        return [], [], []
    columns = len(cost[0])
    assert rows <= columns
    row_dual = [0] * (rows + 1)
    col_dual = [0] * (columns + 1)
    paired_row = [0] * (columns + 1)
    previous = [0] * (columns + 1)
    infinite = 1 + sum(max(row) for row in cost)
    for row in range(1, rows + 1):
        paired_row[0] = row
        column = 0
        distance = [infinite] * (columns + 1)
        used = [False] * (columns + 1)
        while True:
            used[column] = True
            active_row = paired_row[column]
            best = infinite
            for other in range(1, columns + 1):
                if used[other]:
                    continue
                reduced = cost[active_row - 1][other - 1] - row_dual[active_row] - col_dual[other]
                if reduced < distance[other]:
                    distance[other] = reduced
                    previous[other] = column
                if distance[other] < best:
                    best, next_column = distance[other], other
            for other in range(columns + 1):
                if used[other]:
                    row_dual[paired_row[other]] += best
                    col_dual[other] -= best
                else:
                    distance[other] -= best
            column = next_column
            if not paired_row[column]:
                break
        while column:
            last = previous[column]
            paired_row[column] = paired_row[last]
            column = last
    chosen = [None] * rows
    for column, row in enumerate(paired_row[1:]):
        if row:
            chosen[row - 1] = column
    return chosen, row_dual[1:], col_dual[1:]


def verify_certificate(cost, assignment, row_dual, col_dual):
    assert len(assignment) == len(row_dual) == len(cost)
    if not assignment:
        assert not cost and not row_dual and not col_dual
        return 0
    assert len(col_dual) == len(cost[0])
    assert len(set(assignment)) == len(assignment)
    assert all(0 <= column < len(col_dual) for column in assignment)
    assert all(value <= 0 for value in col_dual)
    assert all(row_dual[i] + col_dual[j] <= cell
               for i, row in enumerate(cost) for j, cell in enumerate(row))
    primal = sum(cost[i][j] for i, j in enumerate(assignment))
    assert primal == sum(row_dual) + sum(col_dual)
    return primal


def label_costs(cribs, deletions, menu):
    seen = Counter()
    compatible = defaultdict(Counter)
    last_symbol = defaultdict(list)
    for j, pair in enumerate(menu):
        last_symbol[pair[-1]].append(j)
    pair_index = {pair: j for j, pair in enumerate(menu)}
    for crib, dropped in zip(cribs, deletions):
        glyphs, text = crib["glyphs"], crib["text"]
        for index, position in enumerate(dropped):
            glyph = glyphs[position]
            clear_before = position - index
            seen[glyph] += 1
            if clear_before == 1:
                compatible[glyph].update(last_symbol[text[0]])
            else:
                pair = text[clear_before - 2:clear_before]
                if pair in pair_index:
                    compatible[glyph][pair_index[pair]] += 1
    labels = sorted(seen)
    return labels, [[seen[label] - compatible[label][j] for j in range(len(menu))] for label in labels]


def replay_costs(cribs, deletions, menu):
    contexts_by_glyph = defaultdict(list)
    for crib, dropped in zip(cribs, deletions):
        prefixes = iter(crib["text"])
        removed = set(dropped)
        prior = ""
        for position, glyph in enumerate(crib["glyphs"]):
            if position in removed:
                contexts_by_glyph[glyph].append(prior)
            else:
                prior = (prior + next(prefixes))[-2:]
        assert next(prefixes, None) is None
    labels = sorted(contexts_by_glyph)
    costs = []
    for label in labels:
        costs.append([sum(not pair.endswith(context) for context in contexts_by_glyph[label]) for pair in menu])
    return labels, costs


def exact_score(cribs, deletions, menu):
    labels, cost = label_costs(cribs, deletions, menu)
    assignment, row_dual, col_dual = minimum_assignment(cost)
    assert (labels, cost) == replay_costs(cribs, deletions, menu)
    total = verify_certificate(cost, assignment, row_dual, col_dual)
    return total, {
        "labels": labels,
        "columns": assignment,
        "rows_dual": row_dual,
        "columns_dual": col_dual,
    }


def tiny_matching_checks():
    rng = random.Random(168311)
    tests = 0
    for columns in range(1, 7):
        for rows in range(columns + 1):
            for _ in range(7):
                cost = [[rng.randrange(10) for _ in range(columns)] for _ in range(rows)]
                cert = minimum_assignment(cost)
                exact = verify_certificate(cost, *cert)
                brute = min(sum(cost[i][j] for i, j in enumerate(assignment))
                            for assignment in itertools.permutations(range(columns), rows))
                assert exact == brute
                tests += 1
    return tests
