"""Price the marker hit while preserving panel-internal and same-clock repeats."""
from __future__ import annotations

import argparse
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
import time

from crib import WORDS, forks
from run import RESULTS, PROTOCOL, load_eyes, sha
from interruption import catalogue, evaluate
from oracle import oracle_forks
from replay import signature

SEED = 278226671
DEPTH = 40
DRAWS = 199
CAP = 256


class ColoringCap(Exception):
    """The specified finite greedy-retry budget was exhausted."""


def legal(colors, neighbors, bans, fixed):
    return (
        all(colors[i] == g for i, g in fixed.items())
        and all(colors[i] not in forbids for i, forbids in enumerate(bans))
        and all(colors[i] != colors[j] for i, edges in enumerate(neighbors) for j in edges)
    )


def draw_colorings(neighbors, bans, fixed, palette, rng, cap=CAP):
    vertices = [i for i in range(len(neighbors)) if i not in fixed]
    for attempt in range(cap):
        colors = dict(fixed)
        order = vertices.copy()
        rng.shuffle(order)
        for node in order:
            conflict = bans[node] | {colors[v] for v in neighbors[node] if v in colors}
            options = [color for color in palette if color not in conflict]
            if not options:
                break
            colors[node] = rng.choice(options)
        else:
            result = tuple(colors[i] for i in range(len(neighbors)))
            assert legal(result, neighbors, bans, fixed)
            return result, attempt
    raise ColoringCap(f"greedy coloring failed in {cap} attempts")


def small_graphs():
    rng = Random(SEED + 1)
    summary = Counter()
    for _ in range(64):
        n = rng.randrange(3, 7)
        palette = (0, 1, 2)
        edges = [set() for _ in range(n)]
        for i, j in combinations(range(n), 2):
            if rng.random() < 0.32:
                edges[i].add(j)
                edges[j].add(i)
        bans = [set()]
        for _ in range(1, n):
            bans.append({rng.choice(palette)} if rng.random() < 0.15 else set())
        fixed = {0: 0}
        feasible = {x for x in product(palette, repeat=n) if legal(x, edges, bans, fixed)}
        try:
            sample, _ = draw_colorings(edges, bans, fixed, palette, rng, cap=64)
        except ColoringCap:
            assert not feasible
            summary["unsatisfiable"] += 1
        else:
            assert sample in feasible
            summary["satisfiable"] += 1
    triangle = [{1, 2}, {0, 2}, {0, 1}]
    try:
        draw_colorings(triangle, [set() for _ in triangle], {0: 0}, (0, 1), rng, cap=8)
    except ColoringCap:
        summary["contradictory_cap"] += 1
    else:
        raise AssertionError("a triangle cannot have a two-coloring")
    return dict(summary)


def build_graph(eyes):
    keys = sorted({(panel, g) for panel, body in enumerate(eyes) for g in body[:DEPTH]})
    vertices = {key: i for i, key in enumerate(keys)}
    parent = list(range(len(keys)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for cell in range(DEPTH):
        labels = {}
        for panel, body in enumerate(eyes):
            g = body[cell]
            node = root(vertices[panel, g])
            before = root(labels.setdefault(g, node))
            if node != before:
                parent[node] = before
    distinct = sorted({root(i) for i in vertices.values()})
    components = {r: j for j, r in enumerate(distinct)}
    collapsed = {key: components[root(i)] for key, i in vertices.items()}
    codes = tuple(tuple(collapsed[panel, g] for g in body[:DEPTH]) for panel, body in enumerate(eyes))
    graph = [set() for _ in distinct]

    def edge(i, j):
        if i != j:
            graph[i].add(j)
            graph[j].add(i)

    for row in codes:
        for i, j in combinations(sorted(set(row)), 2):
            edge(i, j)
    for cell in range(DEPTH):
        for i, j in combinations(sorted({row[cell] for row in codes}), 2):
            edge(i, j)

    fixed = {codes[0][0]: 66}
    assert all(row[0] == codes[0][0] for row in codes)
    bans = [set() if i in fixed else {66} for i in range(len(graph))]
    for panel, row in enumerate(codes):
        bans[row[-1]].add(eyes[panel][DEPTH])
    original = {collapsed[key]: key[1] for key in keys}
    old_colors = tuple(original[i] for i in range(len(graph)))
    assert legal(old_colors, graph, bans, fixed)
    assert all(tuple(old_colors[c] for c in row) == body[:DEPTH] for row, body in zip(codes, eyes))
    return graph, bans, fixed, codes


def audit(original, shuffled, expected_forks):
    assert oracle_forks(shuffled) == expected_forks
    for before, after in zip(original, shuffled):
        assert signature(before[:DEPTH]) == signature(after[:DEPTH])
        assert before[DEPTH:] == after[DEPTH:]
        assert all((a == 66) == (b == 66) for a, b in zip(before, after))
        assert not any(a == b for a, b in zip(after, after[1:]))
    for cell in range(DEPTH):
        assert signature(row[cell] for row in original) == signature(row[cell] for row in shuffled)


def protocol():
    text = PROTOCOL.read_text()
    heading = "### Follow-up 7 — Preserve both kinds of repeats in the marker null\n"
    return text.split(heading, 1)[1].split("\n#### Outcome\n", 1)[0]


def record():
    tested = small_graphs()
    eyes, _ = load_eyes()
    splits = forks(eyes)
    rows = catalogue(eyes)
    max_cell = max(
        row.starts[s] + len(WORDS[t]) + row.spaces + 6 + (s == row.interrupted_side) - 1
        for row in rows for s, t in enumerate((row.title, 1 - row.title))
    )
    assert max_cell == DEPTH - 1
    observed, _ = evaluate(WORDS, eyes, rows)
    pref = ["E4", "E5", "MAIESTAS", 19, 17, False, 20, "E5", 19]
    target, = [row for row in rows if row.serialize() == pref]
    fit, _ = evaluate(WORDS, eyes, [target])
    assert fit["maximum"] == observed["maximum"] == 4

    graph, bans, fixed, codes = build_graph(eyes)
    rng = Random(SEED)
    null = []
    for _ in range(DRAWS):
        try:
            colors, retries = draw_colorings(graph, bans, fixed, range(83), rng)
        except ColoringCap:
            return {"qualification": tested, "tested": len(rows), "observed": observed,
                    "controls": null, "status": "UNKNOWN", "failed_draw": len(null) + 1}
        shuffled = tuple(tuple(colors[k] for k in row) + before[DEPTH:] for row, before in zip(codes, eyes))
        audit(eyes, shuffled, splits)
        outcome, _ = evaluate(WORDS, shuffled, rows)
        hit, _ = evaluate(WORDS, shuffled, [target])
        change = sum(a != b for old, new in zip(eyes, shuffled) for a, b in zip(old[:DEPTH], new[:DEPTH]))
        null.append(dict(outcome, target_score=hit["maximum"], target_exact=hit["exact"],
                         changed_glyphs=change, colors=len(set(colors)), retries=retries))
    return {
        "qualification": tested, "tested": len(rows), "observed": observed, "controls": null,
        "max_body_cell": max_cell, "components": len(graph),
        "distinct_inequality_edges": sum(map(len, graph)) // 2, "status": "COMPLETE",
        "inclusive_tail": 1 + sum(draw["maximum"] >= observed["maximum"] for draw in null),
        "denominator": 1 + len(null),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True)
    args = parser.parse_args()
    t0 = time.perf_counter()
    fixed = protocol()
    result = record()
    result.update(
        started_utc=args.started_utc, elapsed_s=time.perf_counter() - t0,
        protocol_sha256=sha(fixed.encode()), source_sha256=sha(Path(__file__).read_bytes()), seed=SEED,
    )
    (RESULTS / "recurrence_null.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print({k: result.get(k) for k in ("elapsed_s", "tested", "status", "inclusive_tail", "denominator")})


if __name__ == "__main__":
    main()
