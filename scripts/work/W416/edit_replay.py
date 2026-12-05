"""Re-solve the edit bounds with connected-component subset enumeration."""

from __future__ import annotations

import json
import random
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import permutations, product
from time import perf_counter

from scripts.work.W416 import edit_bound, release_replay
from scripts.work.W416 import replay as audit


def maximum(weights):
    edges = defaultdict(dict)
    for (a, b), count in weights.items():
        edges[(0, a)][(1, b)] = count
        edges[(1, b)][(0, a)] = count
    unused = set(edges)
    total = max_small_side = 0
    while unused:
        seed = unused.pop()
        stack = [seed]
        component = {seed}
        while stack:
            current = stack.pop()
            for neighbor in edges[current]:
                if neighbor in unused:
                    unused.remove(neighbor)
                    component.add(neighbor)
                    stack.append(neighbor)
        sides = [[point for point in component if point[0] == side] for side in (0, 1)]
        if len(sides[1]) > len(sides[0]):
            sides.reverse()
        larger, smaller = sides
        max_small_side = max(max_small_side, len(smaller))
        addresses = {point: 1 << i for i, point in enumerate(smaller)}
        options = [tuple((addresses[b], weight) for b, weight in edges[a].items()) for a in larger]

        @lru_cache(maxsize=None)
        def walk(index, occupied):
            if index == len(larger):
                return 0
            return max([walk(index + 1, occupied)] +
                       [weight + walk(index + 1, occupied | bit) for bit, weight in options[index] if not occupied & bit])

        total += walk(0, 0)
    return total, max_small_side


def recount(tokens, ranks):
    weights = Counter(zip(tokens, ranks))
    exact, size = maximum(weights)
    relaxed = sum(max(count for (a, _), count in weights.items() if a == token) for token in set(tokens))
    return len(tokens) - exact, len(tokens) - relaxed, size


def scalar_control():
    rng = random.Random(41620261207)
    for _ in range(256):
        n = rng.randrange(1, 7)
        m = rng.randrange(1, 7)
        matrix = [[rng.randrange(4) if rng.random() < 0.6 else 0 for _ in range(m)] for _ in range(n)]
        best = max(sum(row[j] for row, j in zip(matrix, labels) if j < m)
                   for labels in permutations(range(max(n, m)), n))
        sparse = {(i, j): value for i, row in enumerate(matrix) for j, value in enumerate(row) if value}
        assert best == maximum(sparse)[0] == edit_bound.retained_weight(matrix)
    for _ in range(48):
        tokens = [0, 1, 2, 1, 0, 2, 3, 3, 4, 4]
        chart = rng.sample(range(83), 6)
        body = [chart[token] for token in tokens]
        assert recount(tokens, body)[:2] == edit_bound.losses(tokens, body) == (0, 0)
        body[rng.randrange(len(body))] = chart[-1]
        assert recount(tokens, body)[:2] == edit_bound.losses(tokens, body) == (1, 1)
    return 256, 96


def main():
    before = perf_counter()
    saved = audit.load_json(audit.RESULTS / "EDIT_BOUND.json")
    raw, physical, seams = audit.reconstruct()
    atlas = list(audit.atlas_rows(raw))
    source = release_replay.recompute_tags()
    solo, linked, _, _ = release_replay.solo_table(source, raw, seams, atlas)
    singles = []
    biggest = 0
    prefix_lags = Counter()
    for p, ranks in raw.items():
        for a, b, _, d, e in zip(ranks, ranks[1:], ranks[2:], ranks[3:], ranks[4:]):
            prefix_lags["windows"] += 1
            prefix_lags["lag2_middle"] += b == d
            prefix_lags["lag4_ends"] += a == e
            prefix_lags["both"] += b == d and a == e
    for book, verse in enumerate(source):
        tokens = verse[0]
        assert tokens[0] == tokens[4] and tokens[1] == tokens[3]
        for panel, ranks in raw.items():
            for i in range(len(ranks) + 1 - len(tokens)):
                a, b, size = recount(tokens, ranks[i:i + len(tokens)])
                biggest = max(biggest, size)
                singles.append([book, panel, i, a, b])
    assert singles == saved["single_first_line"]
    teacher = {}
    for key, spans in solo.items():
        rows = [raw[panel][begin:end] for panel, begin, end in spans[:2]]
        a, b, size = recount(source[key[0]][0] + source[key[0]][1], rows[0] + rows[1])
        teacher[key] = (a, b)
        biggest = max(biggest, size)
    assert [[*key, *row] for key, row in sorted(teacher.items())] == saved["teacher_legs"]
    pair_rows = []
    for passage, reverse, left, right in linked:
        for a, b in product(left, right):
            if audit.occupied((solo[a],), physical).isdisjoint(audit.occupied((solo[b],), physical)):
                la, lr = teacher[a]
                ra, rr = teacher[b]
                pair_rows.append([passage, reverse, a[2], b[2], a[3], b[3],
                                  la + ra, lr + rr, (la + 1) // 2 + (ra + 1) // 2])
    assert sorted(pair_rows, key=lambda row: row[:6]) == saved["paired"]
    toys, planted = scalar_control()
    report = {
        "first_lines": len(singles), "teacher_geometries": len(teacher), "pair_geometries": len(pair_rows),
        "largest_smaller_component_side": biggest, "toy_exhaustive_cases": toys, "plant_and_mutation_checks": planted,
        "satas_prefix_requirements": dict(prefix_lags), "runtime_seconds": perf_counter() - before,
    }
    (audit.RESULTS / "EDIT_REPLAY.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
