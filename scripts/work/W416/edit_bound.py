"""Finite minimum tagged-token edit bounds for the apostrophe-aware cribs."""

from __future__ import annotations

import json
from itertools import product
from time import perf_counter

from scripts.work.W416 import release
from scripts.work.W416 import screen as run


def retained_weight(weights):
    """Maximum-weight injective binding with one unused-rank column per token."""
    n = len(weights)
    m = len(weights[0]) + n
    ceiling = max(max(row) for row in weights)
    costs = [[ceiling - weight for weight in row] + [ceiling] * n for row in weights]

    # Shortest augmenting paths for rectangular assignment, with dual potentials.
    u = [0] * (n + 1)
    v = [0] * (m + 1)
    matching = [0] * (m + 1)
    parent = [0] * (m + 1)
    for i in range(1, n + 1):
        matching[0] = i
        j = 0
        used = [False] * (m + 1)
        slack = [float("inf")] * (m + 1)
        while True:
            used[j] = True
            row = matching[j]
            best, next_column = float("inf"), 0
            for column in range(1, m + 1):
                if not used[column]:
                    value = costs[row - 1][column - 1] - u[row] - v[column]
                    if value < slack[column]:
                        slack[column], parent[column] = value, j
                    if slack[column] < best:
                        best, next_column = slack[column], column
            for column in range(m + 1):
                if used[column]:
                    u[matching[column]] += best
                    v[column] -= best
                else:
                    slack[column] -= best
            j = next_column
            if matching[j] == 0:
                break
        while j:
            previous = parent[j]
            matching[j] = matching[previous]
            j = previous
    primal = sum(costs[row - 1][column - 1] for column, row in enumerate(matching[1:], 1) if row)
    assert sum(row > 0 for row in matching[1:]) == n
    assert primal == sum(u[1:]) + sum(v[1:])
    assert all(value <= 0 for value in v[1:])
    assert all(u[i + 1] + v[j + 1] <= cost for i, row in enumerate(costs) for j, cost in enumerate(row))
    return n * ceiling - primal


def losses(tokens, ranks):
    tokens_used = {token: i for i, token in enumerate(sorted(set(tokens)))}
    ranks_used = {rank: j for j, rank in enumerate(sorted(set(ranks)))}
    weights = [[0] * len(ranks_used) for _ in tokens_used]
    for token, rank in zip(tokens, ranks):
        weights[tokens_used[token]][ranks_used[rank]] += 1
    injective = retained_weight(weights)
    repeated_only = sum(max(row) for row in weights)
    return len(tokens) - injective, len(tokens) - repeated_only


def first_census(source, bodies):
    rows = []
    for book, verse in enumerate(source):
        line = verse[0]
        for panel, body in bodies.items():
            for begin in range(len(body) - len(line) + 1):
                rows.append([book, panel, begin, *losses(line, body[begin:begin + len(line)])])
    return rows


def teacher_census(source, bodies, index):
    computed = {}
    for key, spans in index[-1][3].items():
        if spans is not None:
            verse = source[key[0]]
            ranks = sum((bodies[p][a:b] for p, a, b in spans[:2]), [])
            computed[key] = losses(verse[0] + verse[1], ranks)
    return computed


def pairs(index, computed):
    rows = []
    for passage, reverse, choices, coords, _, _ in index:
        for a, b in product(*choices):
            if run.disjoint(coords[a], coords[b]):
                injective_a, repeated_a = computed[a]
                injective_b, repeated_b = computed[b]
                rows.append([passage, reverse, a[2], b[2], a[3], b[3],
                             injective_a + injective_b, repeated_a + repeated_b,
                             (injective_a + 1) // 2 + (injective_b + 1) // 2])
    return sorted(rows, key=lambda row: row[:6])


def bounds(records):
    return [dict(zip(("min", "max"), (min(column), max(column)))) for column in zip(*records)]


def main():
    before = perf_counter()
    source, _ = release.alternate_verse()
    bodies, seams = run.read_carrier()
    atlas = run.read_atlas()
    index = list(release.geometry_index(source, atlas, bodies, seams))
    starts = first_census(source, bodies)
    teachers = teacher_census(source, bodies, index)
    paired = pairs(index, teachers)
    receipt = {
        "single_first_line": starts,
        "teacher_legs": [[*key, *row] for key, row in sorted(teachers.items())],
        "paired": paired,
        "first_line_bounds": [bounds([row[-2:] for row in starts if row[0] == book]) for book in range(2)],
        "teacher_bounds": [bounds([row for key, row in teachers.items() if key[0] == book]) for book in range(2)],
        "paired_bounds": bounds([row[-3:] for row in paired]),
        "best_pair": min(paired, key=lambda row: (row[-3], row[-1], row[:6])),
        "runtime_seconds": perf_counter() - before,
    }
    run.write_json(run.RESULTS / "EDIT_BOUND.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key not in ("single_first_line", "teacher_legs", "paired")},
                     indent=2))


if __name__ == "__main__":
    main()
