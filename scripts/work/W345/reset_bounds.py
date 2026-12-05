#!/usr/bin/env python3
"""Compute conditional reset-state bounds from pairwise opening forks."""

from itertools import combinations, product
import json
from time import perf_counter

import replay
import screen

HEAD_PANELS = screen.NAMES[:6]
MAX_LOOKAHEAD = 19


def prefix_length(left, right):
    matched = 0
    for a, b in zip(left, right):
        if a != b:
            break
        matched += 1
    return matched


def first_fork(left, right, shared):
    return shared + 1 if shared < min(len(left), len(right)) else None


def source_heads(words, arm, assignment):
    earth, _, sky, _ = screen.normal_form(words, arm)
    if assignment == "earth-east":
        east, west = earth, sky
    else:
        east, west = sky, earth
    return tuple("".join(east if name.startswith("east") else west) for name in HEAD_PANELS)


def pair_bounds(source, glyphs):
    rows = []
    for i, j in combinations(range(len(source)), 2):
        p_prefix = prefix_length(source[i], source[j])
        c_prefix = prefix_length(glyphs[i], glyphs[j])
        p = first_fork(source[i], source[j], p_prefix)
        c = first_fork(glyphs[i], glyphs[j], c_prefix)
        a = max(0, p_prefix + 1 - c) if c is not None else 0
        b = max(0, c_prefix + 1 - p) if p is not None else 0
        rows.append({"pair": [i, j], "letter_prefix": p_prefix, "glyph_prefix": c_prefix,
                     "letter_fork": p, "glyph_fork": c, "encoder_min": a, "decoder_min": b})
    return rows


def edges(rows, encode, decode):
    return {tuple(row["pair"]) for row in rows
            if row["encoder_min"] > encode or row["decoder_min"] > decode}


def prefix_violation(inputs, outputs, delay):
    known = min(len(inputs[0]), len(inputs[1])) - delay
    for i, (a, b) in enumerate(zip(*outputs), 1):
        if i > known:
            return False
        if a != b and inputs[0][:i + delay] == inputs[1][:i + delay]:
            return True
    return False


def direct_edges(source, glyphs, encode, decode):
    conflicts = set()
    for i, j in combinations(range(len(source)), 2):
        plaintexts = source[i], source[j]
        ciphertexts = glyphs[i], glyphs[j]
        if (prefix_violation(plaintexts, ciphertexts, encode)
                or prefix_violation(ciphertexts, plaintexts, decode)):
            conflicts.add((i, j))
    return conflicts


def coloring(n, conflicts):
    neighbors = [set() for _ in range(n)]
    for i, j in conflicts:
        neighbors[i].add(j)
        neighbors[j].add(i)
    order = sorted(range(n), key=lambda i: (-len(neighbors[i]), i))
    colors = {}

    def visit(i, used, limit):
        if i == n:
            return True
        node = order[i]
        banned = {colors[neighbor] for neighbor in neighbors[node] if neighbor in colors}
        for color in range(min(limit, used + 1)):
            if color in banned:
                continue
            colors[node] = color
            if visit(i + 1, max(used, color + 1), limit):
                return True
            del colors[node]
        return False

    for k in range(1, n + 1):
        if visit(0, 0, k):
            return k
    raise AssertionError("Distinct colors always suffice")


def partitions(prefix, n):
    if len(prefix) == n:
        yield prefix
        return
    for k in range(max(prefix, default=-1) + 2):
        yield from partitions(prefix + (k,), n)


def partitions_index(n):
    rows = []
    for grouping in partitions((), n):
        within = {(i, j) for i, j in combinations(range(n), 2) if grouping[i] == grouping[j]}
        rows.append((max(grouping) + 1, within))
    return sorted(rows, key=lambda row: row[0])


def partition_bound(index, conflicts):
    return next(k for k, within in index if within.isdisjoint(conflicts))


def verify_tiny():
    pairs = tuple(combinations(range(5), 2))
    index = partitions_index(5)
    assert len(index) == 52
    for flags in product((False, True), repeat=len(pairs)):
        conflicts = {pair for pair, include in zip(pairs, flags) if include}
        assert coloring(5, conflicts) == partition_bound(index, conflicts)
    return 2 ** len(pairs)


def calibration(words):
    rows = []
    for i in range(24):
        rival_type, positive, rival = screen.plant(words, i)
        arm, assignment, _ = screen.MENU[i % len(screen.MENU)]
        source = source_heads(words, arm, assignment)
        outcomes = []
        for panels in (positive, rival):
            glyphs = tuple(panels[name].values[1:] for name in HEAD_PANELS)
            glyphs = tuple(tape[:len(head)] for tape, head in zip(glyphs, source))
            graph = edges(pair_bounds(source, glyphs), 0, 0)
            assert graph == direct_edges(source, glyphs, 0, 0)
            result = coloring(6, graph)
            assert result == partition_bound(partitions_index(6), graph)
            outcomes.append(result)
        assert outcomes == [1, 2 if rival_type == "independent" else 1]
        rows.append({"packet": i, "rival": rival_type, "colors": outcomes})
    return rows


def evaluate(source, glyphs, index):
    bounds = pair_bounds(source, glyphs)
    grid = []
    for a in range(MAX_LOOKAHEAD + 1):
        row = []
        for b in range(MAX_LOOKAHEAD + 1):
            conflict_graph = edges(bounds, a, b)
            assert conflict_graph == direct_edges(source, glyphs, a, b)
            minimum = coloring(6, conflict_graph)
            assert minimum == partition_bound(index, conflict_graph)
            row.append(minimum)
        grid.append(row)
    cap = [max(row[name] for row in bounds) for name in ("encoder_min", "decoder_min")]
    within_side = [row for row in bounds if row["pair"][0] % 2 == row["pair"][1] % 2]
    side_cap = [max(row[name] for row in within_side) for name in ("encoder_min", "decoder_min")]
    return {"pairs": bounds, "grid": grid, "common_reset_least_caps": cap,
            "side_reset_least_caps": side_cap, "symmetric_caps": [grid[d][d] for d in range(len(grid))]}


def run():
    t0, started = perf_counter(), screen.utc()
    tiny = verify_tiny()
    words, _ = screen.source_text(screen.SOURCE.read_bytes())
    plants = calibration(words)
    csv = screen.CSV.read_bytes()
    physical = replay.PHYSICAL.read_bytes()
    panels = screen.csv_panels(csv)
    independent = replay.physical_panels(physical, csv)
    assert all(panels[name].values == independent[name][0] for name in HEAD_PANELS)
    glyphs = tuple(independent[name][0][1:] for name in HEAD_PANELS)
    index = partitions_index(6)
    assert len(index) == 203

    cases = []
    for arm, assignment in product(screen.ARMS, screen.ASSIGNMENTS):
        source = source_heads(words, arm, assignment)
        cases.append(evaluate(source, glyphs, index))
    assert all(case == cases[0] for case in cases)
    screen.write("reset_bounds.json", {
        "started_utc": started, "finished_utc": screen.utc(), "elapsed_seconds": perf_counter() - t0,
        "max_lookahead": MAX_LOOKAHEAD, "tiny_graph_checks": tiny, "calibration": plants,
        "cipher_panel_order": HEAD_PANELS, "invariant_over_four_source_settings": True, **cases[0],
    })
    print(json.dumps({key: value for key, value in cases[0].items() if key != "grid"}))


if __name__ == "__main__":
    run()
