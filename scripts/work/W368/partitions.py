"""Anonymous partition compatibility and omission certificates for W368."""

from collections import Counter, defaultdict
from itertools import combinations
import json
from math import inf
import time

import replay
import screen


def first_clash(a, b):
    return next(([i, j, a[i] == a[j]] for j in range(len(a)) for i in range(j)
                 if (a[i] == a[j]) != (b[i] == b[j])), None)


def contingency(a, b):
    rows = {x: i for i, x in enumerate(dict.fromkeys(a))}
    cols = {x: i for i, x in enumerate(dict.fromkeys(b))}
    cost = [[0] * len(cols) for _ in rows]
    for x, y in zip(a, b):
        cost[rows[x]][cols[y]] += 1
    return cost


def hungarian_gain(weights):
    # Rectangular assignment with row/column dual potentials, on negative weights.
    if len(weights) > len(weights[0]):
        weights = list(zip(*weights))
    height, width = len(weights), len(weights[0])
    u, v = [0] * (height + 1), [0] * (width + 1)
    row_for_col = [0] * (width + 1)
    parent = [0] * (width + 1)
    for row in range(1, height + 1):
        row_for_col[0] = row
        best = [inf] * (width + 1)
        seen = set()
        col = 0
        while True:
            seen.add(col)
            active = row_for_col[col]
            for k in range(1, width + 1):
                if k not in seen:
                    candidate = -weights[active - 1][k - 1] - u[active] - v[k]
                    if candidate < best[k]:
                        best[k] = candidate
                        parent[k] = col
            step, next_col = min((best[k], k) for k in range(1, width + 1) if k not in seen)
            for k in range(width + 1):
                if k in seen:
                    u[row_for_col[k]] += step
                    v[k] -= step
                else:
                    best[k] -= step
            col = next_col
            if row_for_col[col] == 0:
                break
        while col:
            previous = parent[col]
            row_for_col[col] = row_for_col[previous]
            col = previous
    return sum(weights[row - 1][col - 1] for col, row in enumerate(row_for_col) if col and row)


def mincost_gain(a, b):
    # Successive shortest augmenting paths for unit bipartite flow.
    left = {x: i + 1 for i, x in enumerate(dict.fromkeys(a))}
    right = {y: i + 1 + len(left) for i, y in enumerate(dict.fromkeys(b))}
    sink = len(left) + len(right) + 1
    graph = [[] for _ in range(sink + 1)]

    def edge(u, v, cost):
        graph[u].append([v, len(graph[v]), 1, cost])
        graph[v].append([u, len(graph[u]) - 1, 0, -cost])

    for u in left.values():
        edge(0, u, 0)
    for v in right.values():
        edge(v, sink, 0)
    for (x, y), weight in Counter(zip(a, b)).items():
        edge(left[x], right[y], -weight)
    total = 0
    while True:
        distance = [inf] * len(graph)
        back = [None] * len(graph)
        distance[0] = 0
        for _ in range(len(graph) - 1):
            moved = False
            for u, arcs in enumerate(graph):
                for i, (v, _, cap, cost) in enumerate(arcs):
                    if cap and distance[u] + cost < distance[v]:
                        distance[v] = distance[u] + cost
                        back[v] = u, i
                        moved = True
            if not moved:
                break
        if distance[sink] >= 0:
            return -total
        total += distance[sink]
        v = sink
        while v:
            u, which = back[v]
            forward = graph[u][which]
            forward[2] = 0
            graph[v][forward[1]][2] = 1
            v = u


def distances(a, b):
    assert len(a) == len(b)
    if not a:
        return 0, 0
    table = contingency(a, b)
    weight = hungarian_gain(table)
    assert mincost_gain(a, b) == weight
    injective = len(a) - weight
    many = len(a) - sum(map(max, zip(*table)))
    groups = defaultdict(Counter)
    for token, observed in zip(a, b):
        groups[observed][token] += 1
    assert many == sum(sum(g.values()) - max(g.values()) for g in groups.values())
    assert (injective == 0) == (first_clash(a, b) is None)
    return injective, many


def tiny_partitions(n):
    if n == 0:
        return [()]
    return [pat + (v,) for pat in tiny_partitions(n - 1) for v in range(max(pat, default=-1) + 2)]


def brute_kept(a, b, injective):
    for width in range(len(a), -1, -1):
        for kept in combinations(range(len(a)), width):
            if all((a[i] == a[j]) == (b[i] == b[j]) if injective
                   else (b[i] != b[j] or a[i] == a[j]) for i, j in combinations(kept, 2)):
                return width
    raise AssertionError('The empty retained set is feasible')


def check_small():
    checked = 0
    for n in range(6):
        catalog = tiny_partitions(n)
        for a in catalog:
            for b in catalog:
                d, m = distances(a, b)
                assert d == n - brute_kept(a, b, True)
                assert m == n - brute_kept(a, b, False)
                checked += 1
    return checked


def complete_shared(a, b, length):
    mapping = [{}, {}]
    values = []
    next_label = 0
    for i in range(length):
        observations = [(j, seq[i]) for j, seq in enumerate((a, b)) if i < len(seq)]
        present = {mapping[j][token] for j, token in observations if token in mapping[j]}
        assert len(present) <= 1
        if present:
            value = present.pop()
        else:
            value = next_label
            next_label += 1
        for j, token in observations:
            mapping[j][token] = value
        values.append(value)
    for i, tokens in enumerate((a, b)):
        assert len(mapping[i]) == len(set(mapping[i].values()))
        assert replay.representatives(tokens) == replay.representatives(values[:len(tokens)])
    return values


def compare_setting(setting, source, eyes, phase):
    start = setting.starts
    panels = setting.panels
    windows = []
    legs = []
    width = setting.core[0][1] - setting.core[0][0]
    for i in range(2):
        lines = source[setting.unit][i ^ setting.assignment][0]
        selected = sum(lines[:2] if phase == 'training' else lines, ())
        offset = setting.core[i][0] - start[i]
        assert offset >= 0
        windows.append(selected[offset:offset + width])
        seen = eyes[panels[i]][start[i]:start[i] + len(selected)]
        d, m = distances(selected, seen)
        same = first_clash(selected, seen)
        if same is not None:
            same = [start[i] + same[0], start[i] + same[1], same[2]]
        legs.append({'width': len(selected), 'injective': d, 'homophonic': m, 'clash': same,
                     'source_doubles': [k for k in range(1, len(selected)) if selected[k] == selected[k - 1]],
                     'eye_doubles': sum(a == b for a, b in zip(seen, seen[1:]))})
    shared_width = min(map(len, windows))
    a, b = [span[:shared_width] for span in windows]
    gaps, _ = distances(a, b)
    clash = first_clash(a, b)
    witness = complete_shared(*windows, width) if clash is None else None
    if clash:
        p, q, same = clash
        obstruction = {'relative': [p, q], 'tokens': ((a[p], a[q]), (b[p], b[q])),
                       'confinement_leg': setting.assignment, 'left_equal': same}
    else:
        obstruction = None
    return {'shared_coverage': list(map(len, windows)), 'source_distance': gaps,
            'obstruction': obstruction, 'pattern_witness': witness, 'eyes': legs}


def run():
    begin = time.perf_counter()
    stamped = screen.utc()
    _, _, _, raw = replay.source_parts()
    source = replay.reorder(raw, [range(len(line)) for line in raw['letters']])
    eyes, n_physical = replay.rebuild_eyes()
    settings = [s for s in screen.menu(replay.atlas_rows(eyes), source) if s.eligible]
    stats = {'started_utc': stamped, 'settings': {}, 'tiny_tests': check_small()}
    for setting in settings:
        stats['settings'][setting.key] = {phase: compare_setting(setting, source, eyes, phase)
                                          for phase in ('training', 'full')}
    stats['physical_triangles'] = n_physical
    stats['end_utc'] = screen.utc()
    stats['seconds'] = round(time.perf_counter() - begin, 6)
    screen.write(screen.RESULTS / 'partition_distances.json', stats)
    print(json.dumps({key: stats[key] for key in ('tiny_tests', 'seconds', 'end_utc')}))


if __name__ == '__main__':
    run()
