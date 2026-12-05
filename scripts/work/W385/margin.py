"""Exact number of cell changes required by a single one-to-one chart."""

from collections import Counter, defaultdict, deque
from itertools import combinations, product
from time import perf_counter

import alternatives as alt
import collapse
import replay
import screen


def assignment(cost):
    """Minimum-weight rectangular assignment with row/column dual variables."""
    n, m = len(cost), len(cost[0])
    u, v = [0] * (n + 1), [0] * (m + 1)
    matched, path = [0] * (m + 1), [0] * (m + 1)
    for row in range(1, n + 1):
        matched[0] = row
        current = 0
        visited = [False] * (m + 1)
        slack = [10**9] * (m + 1)
        while True:
            visited[current] = True
            owner = matched[current]
            delta, target = 10**9, 0
            for col in range(1, m + 1):
                if visited[col]:
                    continue
                reduced = cost[owner - 1][col - 1] - u[owner] - v[col]
                if reduced < slack[col]:
                    slack[col] = reduced
                    path[col] = current
                if slack[col] < delta:
                    delta, target = slack[col], col
            assert target
            for col in range(m + 1):
                if visited[col]:
                    u[matched[col]] += delta
                    v[col] -= delta
                else:
                    slack[col] -= delta
            current = target
            if not matched[current]:
                break
        while current:
            matched[current] = matched[path[current]]
            current = path[current]
    selected = tuple((row - 1, col - 1) for col, row in enumerate(matched) if col and row)
    return selected, u[1:], v[1:]


def optimum(cost):
    chosen, rows, columns = assignment(cost)
    weight = sum(cost[i][j] for i, j in chosen)
    # Weak duality gives a lower bound for any complete rectangular matching.
    # Equality with this primal witness certifies exact optimality.
    assert sorted(i for i, _ in chosen) == list(range(len(cost)))
    assert len({j for _, j in chosen}) == len(chosen)
    assert max(columns) <= 0
    assert all(r + c <= w for r, line in zip(rows, cost) for c, w in zip(columns, line))
    assert weight == sum(rows) + sum(columns)
    return -weight


def cost_matrix(text, values):
    counts = defaultdict(Counter)
    for a, g in zip(text, values):
        counts[a][g] += 1
    glyphs = sorted(set(values))
    if len(glyphs) < len(counts):
        extras = [rank for rank in range(83) if rank not in glyphs]
        glyphs.extend(extras[:len(counts) - len(glyphs)])
    return [[-hist[g] for g in glyphs] for hist in counts.values()]


def retained_flow(text, values):
    """Independent sparse maximum-weight matching via residual augmenting paths."""
    weights = Counter(zip(text, values))
    names = {a: i + 2 for i, a in enumerate(sorted(set(text)))}
    glyphs = {g: i + 2 + len(names) for i, g in enumerate(sorted(set(values)))}
    source, sink = 0, 1
    network = [[] for _ in range(2 + len(names) + len(glyphs))]

    def connect(left, right, cost):
        network[left].append([right, cost, 1, len(network[right])])
        network[right].append([left, -cost, 0, len(network[left]) - 1])

    for i in names.values():
        connect(source, i, 0)
    for j in glyphs.values():
        connect(j, sink, 0)
    for (a, g), mass in weights.items():
        connect(names[a], glyphs[g], -mass)

    retained = 0
    while True:
        distances = [float("inf")] * len(network)
        paths = [None] * len(network)
        distances[source] = 0
        pending = deque([source])
        queued = {source}
        while pending:
            i = pending.popleft()
            queued.remove(i)
            for index, (j, weight, capacity, _) in enumerate(network[i]):
                n = distances[i] + weight
                if not capacity or n >= distances[j]:
                    continue
                paths[j] = i, index
                distances[j] = n
                if j not in queued:
                    pending.append(j)
                    queued.add(j)
        if distances[sink] >= 0:
            return retained
        retained -= distances[sink]
        j = sink
        while j != source:
            i, index = paths[j]
            forward = network[i][index]
            forward[2] -= 1
            network[j][forward[3]][2] += 1
            j = i


def brute(text, glyphs):
    for size in range(len(text), 0, -1):
        for kept in combinations(range(len(text)), size):
            pairs = set((text[i], glyphs[i]) for i in kept)
            names, ranks = zip(*pairs)
            if len(set(names)) == len(set(ranks)) == len(pairs):
                return size
    return 0


def tiny_cases():
    count = 0
    for size in range(1, 5):
        for text, values in product(product("ABC", repeat=size), product(range(3), repeat=size)):
            assert optimum(cost_matrix(text, values)) == retained_flow(text, values) == brute(text, values)
            count += 1
    return count


def slice_spans(bodies, site, forms):
    return tuple(glyph for (panel, left), text in zip(site, forms) for glyph in bodies[panel][left:left + len(text)])


def screen_margins(bodies, menu, forms):
    text = "".join(forms)
    counts = defaultdict(Counter)
    per_site = []
    closest = {}
    for site, _, group in menu:
        ranks = slice_spans(bodies, site, forms)
        assert len(ranks) == len(text)
        deleted = len(text) - optimum(cost_matrix(text, ranks))
        counts[group][deleted] += 1
        per_site.append(deleted)
        if group not in closest or deleted < closest[group][0]:
            closest[group] = deleted, [site]
        elif deleted == closest[group][0]:
            closest[group][1].append(site)
    replayed = 0
    for distance, sites in closest.values():
        for site in sites:
            observed = slice_spans(bodies, site, forms)
            assert len(text) - retained_flow(text, observed) == distance
            replayed += 1
    return {"counts": {key: sorted(hist.items()) for key, hist in counts.items()}, "minima": closest,
            "scores": per_site, "dual_certificates": len(per_site), "independent_optimum_checks": replayed}


def main():
    start = perf_counter()
    cases = tiny_cases()
    bodies = replay.physical_csv()
    menu = alt.all_sites()
    output = {"tiny_cases": cases, "literal": screen_margins(bodies, menu, screen.SOURCE),
              "collapsed": screen_margins(bodies, menu, collapse.COLLAPSED), "seconds": perf_counter() - start}
    screen.write("margin.json", output, compact=True)
    print(output["seconds"])


if __name__ == "__main__":
    main()
