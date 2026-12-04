"""Certify geometric negatives after eliminating the raw-rank variables."""

from collections import Counter, defaultdict
from itertools import combinations
import json
from time import perf_counter

import geometry_control as model
import replay
import screen

MOD = 83


def chart_expressions(word, relations):
    letters = sorted(set(word))
    index = {c: k for k, c in enumerate(letters)}
    matrix = []
    for (a, t), (b, u) in relations:
        row = [0] * len(letters)
        row[index[a]] += 1
        row[index[b]] -= 1
        matrix.append([a % MOD for a in row] + [(u - t) % MOD])
    pivots = []
    for col in range(len(letters)):
        nonzero = next((i for i in range(len(pivots), len(matrix)) if matrix[i][col]), None)
        if nonzero is None:
            continue
        j = len(pivots)
        matrix[j], matrix[nonzero] = matrix[nonzero], matrix[j]
        denominator = pow(matrix[j][col], -1, MOD)
        row = [element * denominator % MOD for element in matrix[j]]
        matrix[j] = row
        for i in range(len(matrix)):
            if i == j or not matrix[i][col]:
                continue
            multiplier = matrix[i][col]
            matrix[i] = [(x - multiplier * y) % MOD for x, y in zip(matrix[i], row)]
        pivots.append(col)
    if any(row[-1] for row in matrix[len(pivots):]):
        return None
    pivot_rows = dict(zip(pivots, matrix))
    free = sorted(set(range(len(letters))) - set(pivots))
    polynomials = {}
    for letter, col in index.items():
        if col in pivot_rows:
            row = pivot_rows[col]
            polynomials[letter] = (tuple(-row[k] % MOD for k in free), row[-1])
        else:
            polynomials[letter] = (tuple(int(col == k) for k in free), 0)
    return polynomials


def eliminate(word, emissions):
    equations = [(vertices[0], vertex) for vertices in emissions.values() for vertex in vertices[1:]]
    charts = chart_expressions(word, equations)
    if charts is None:
        return None, None
    output = {}
    for group, terms in emissions.items():
        if not terms:
            output[group] = ("independent", group)
            continue
        c, t = terms[0]
        weights, constant = charts[c]
        output[group] = ("chart", weights, (constant + t) % MOD)
    return charts, output


def rank_check(start, word, body):
    emissions = defaultdict(list)
    for t, c in enumerate(word, start):
        emissions[body[t]].append((c, t))
    chart, raw = eliminate(word, emissions)
    if chart is None:
        return "inconsistent_cycle"
    if len(set(raw.values())) != len(raw):
        return "raw_collision"
    if len(set(chart.values())) != len(chart):
        return "letter_collision"
    return "feasible"


def connected_positions(adjacency):
    label = {}
    for index in sorted(adjacency):
        if index in label:
            continue
        label[index] = index
        pending = [index]
        while pending:
            current = pending.pop()
            for other in adjacency[current]:
                if other not in label:
                    label[other] = index
                    pending.append(other)
    return label


def atlas_check(start, word, body, intervals):
    adjacency = defaultdict(set)
    for i in range(start, start + len(word)):
        adjacency[i] = set()
    for begin, end in intervals:
        groups = defaultdict(list)
        for i in range(begin, end):
            groups[body[i]].append(i)
        for group in groups.values():
            for pos in group:
                adjacency[pos].update(group)
    labels = connected_positions(adjacency)
    emissions = {label: [] for label in set(labels.values())}
    for i, c in enumerate(word, start):
        emissions[labels[i]].append((c, i))
    charts, values = eliminate(word, emissions)
    if charts is None:
        return "inconsistent_cycle"
    if len(set(charts.values())) != len(charts):
        return "letter_collision"
    for a, b in intervals:
        groups = {}
        for loc in range(a, b):
            groups.setdefault(body[loc], values[labels[loc]])
        if len(set(groups.values())) != len(groups):
            return "core_collision"
    for i in range(len(body) - 1):
        x = values[labels[i]] if i in labels else ("constant", body[i])
        y = values[labels[i + 1]] if i + 1 in labels else ("constant", body[i + 1])
        if x == y:
            return "adjacent_collision"
    return "feasible"


def replay_witness(result, panel, original, frame, intervals):
    new, word, key, start = result[panel]
    assert len(set(key.values())) == len(key)
    assert all(a != b for a, b in zip(new, new[1:]))
    work_frame = [(xyz, replay.physical.base5(g), g) for (xyz, _, _), g in zip(frame, (frame[0][2],) + new)]
    counts = Counter()
    replay.replay_word(word, key, start, 1, work_frame, counts, "witness")
    for begin, end in intervals:
        a, b = tuple(original[begin:end]), tuple(new[begin:end])
        assert all((a[i] == a[j]) == (b[i] == b[j]) for i in range(len(a)) for j in range(i))
        counts["equality_checks"] += len(a) * (len(a) - 1) // 2
    return counts


def main():
    started = perf_counter()
    atlas, bodies, frames = replay.physical.load_frames()
    paper = replay.load("geometry.json")["opportunity"]
    intervals = defaultdict(set)
    for pair in atlas.values():
        for panel, start, end in pair:
            intervals[panel].add((start, end))
    statuses = {"panel": {}, "atlas": {}}
    audits = {"panel": Counter(), "atlas": Counter()}
    counts = Counter()
    for panel, start, word, (panel_expected, _), (atlas_expected, _) in paper["leg_checks"]:
        body = bodies[panel]
        preset = sorted(intervals[panel])
        projected = (rank_check(start, word, body), atlas_check(start, word, body, preset))
        for scope, status, expected in zip(statuses, projected, (panel_expected, atlas_expected)):
            assert status == expected, (scope, panel, start, status, expected)
            leg = (panel, start, word)
            statuses[scope][leg] = status
            audits[scope][status] += 1
            if status != "feasible":
                continue
            if scope == "panel":
                found, _, witness = model.rank_embedding((leg,), bodies)
                assert found == "feasible" and replay.kernel(witness[panel][0]) == replay.kernel(body)
            else:
                found, _, witness = model.atlas_embedding(leg, body, preset)
                assert found == "feasible"
                assert all(x == y for t, (x, y) in enumerate(zip(body, witness[panel][0]))
                           if not any(a <= t < b for a, b in preset) and not start <= t < start + len(word))
            counts.update(replay_witness(witness, panel, body, frames[panel], preset))
    assert audits == paper["leg_counts"]
    for family, outcomes in statuses.items():
        mixed = []
        cases = model.menu_cases(atlas, bodies)
        for k, legs in cases.items():
            if k[-1] in screen.MIXED and all(outcomes[l] == "feasible" for l in legs):
                mixed.append(tuple(panel for panel, _, _ in legs))
        disjoint = sum(len(set(a + b)) == 4 for a, b in combinations(mixed, 2))
        assert disjoint == paper["selections"][family].get("feasible", 0)
        counts[f"{family}_feasible_disjoint"] = disjoint
    result = {"leg_counts": audits, "replayed": counts, "wall_seconds": perf_counter() - started}
    (replay.OUT / "geometry_replay.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(result)


if __name__ == "__main__":
    main()
