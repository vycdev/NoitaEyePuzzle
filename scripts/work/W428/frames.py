"""One-pupil screen under four views of the native downward triangles."""

import argparse
import csv
import hashlib
import json
import random
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import lcm
from pathlib import Path

import screen


FRAME_NAMES = ("canonical", "screen-slots", "half-turn", "screen-slots+half-turn")
SETTINGS = tuple((name, r+1) for name in FRAME_NAMES for r in range(3))
PLANT_STEPS = 4000
CONTROL_DRAWS = 1999


def typed_graph():
    palette, graph, witnesses, _ = screen.digraph()
    rows = json.loads(screen.ATLAS.read_bytes())["rows"]
    panel_for_id = {row["id"]: row["bodies"] for row in rows}
    physical = {}
    supports = defaultdict(set)
    with screen.TRIGRAMS.open(newline="", encoding="utf-8") as handle:
        for record in csv.DictReader(handle):
            i = int(record["index"])
            name = record["message"]
            panel = name[0].upper() + name[-1]
            shape = int(record["type"] == "down")
            physical[panel, i] = shape
            if i:
                supports[int(record["value"])].add(shape)
    groups = defaultdict(list)
    for i, label in enumerate(palette):
        groups[tuple(sorted(supports[label]))].append(i)
    blocks = dict(sorted(groups.items()))
    typed = []
    for edges, by_pair in zip(graph, witnesses):
        half = []
        for x, y in edges:
            cases = set()
            for row, i, j in by_pair[x, y]:
                a, b = panel_for_id[row]
                cases.add(2*physical[a, i+1] + physical[b, j+1])
            half.append((x, y, sum(1 << case for case in cases)))
        typed.append(tuple(half))
    return palette, typed, blocks


def transformed(palette):
    """Provide one up and four down frames for all physical labels."""
    rotate = (0, 3, 4, 1, 2)
    result = []
    for label in palette:
        a, b, c = screen.digits(label)
        canonical = (a, b, c)
        swap = (b, a, c)
        result.append((canonical, swap, tuple(rotate[x] for x in canonical), tuple(rotate[x] for x in swap)))
    return result


def make_comparisons(typed, palette, shift):
    table = transformed(palette)
    n = len(palette)
    shapes = [
        [tuple(view[mode if down else 0][role] for mode in range(4) for role in range(3)) for view in table]
        for down in (0, 1)
    ]
    single = []
    for i in range(4):
        left, right = shapes[i//2], shapes[i%2]
        single.append([
            [
                sum(1 << (setting*shift) for setting, (a, b) in enumerate(zip(left[x], right[y])) if a == b)
                for y in range(n)
            ]
            for x in range(n)
        ])
    signatures = {sig for group in typed for _, _, sig in group}
    matrices = {}
    full = sum(1 << (setting*shift) for setting in range(12))
    for sig in signatures:
        init = [[full] * n for _ in range(n)]
        for shape in range(4):
            if sig >> shape & 1:
                for x in range(n):
                    for y in range(n):
                        init[x][y] &= single[shape][x][y]
        matrices[sig] = init
    return matrices


def pack_unpack(value, shift):
    return tuple(value >> (j*shift) & ((1 << shift)-1) for j in range(12))


def means_and_aliases(graph, blocks, matrices, shift):
    membership = {v: i for i, block in enumerate(blocks) for v in block}
    signature_counts = [
        Counter((sig, membership[x], membership[y]) for x, y, sig in edges) for edges in graph
    ]
    signature_means = {}
    columns = [[] for _ in SETTINGS]
    for sig, a, b in sorted(set().union(*signature_counts)):
        matrix = matrices[sig]
        count = 0
        by_flags = Counter()
        for x in blocks[a]:
            for y in blocks[b]:
                if x != y:
                    packed = matrix[x][y]
                    by_flags[packed] += 1
                    count += 1
        for packed in sorted(by_flags):
            vector = pack_unpack(packed, shift)
            for k, agree in enumerate(vector):
                columns[k].append(agree)
        total = [0] * len(SETTINGS)
        for packed, frequency in by_flags.items():
            for j, v in enumerate(pack_unpack(packed, shift)):
                total[j] += v*frequency
        signature_means[sig, a, b] = [Fraction(x, count) for x in total]
    joint = [
        [sum(weight*signature_means[key][k] for key, weight in group.items()) for k in range(len(SETTINGS))]
        for group in signature_counts
    ]
    alias = defaultdict(list)
    for k, column in enumerate(columns):
        alias[tuple(column)].append(k)
    return joint, list(alias.values())


def matrices_for_edges(graph, matrices):
    return [tuple((x, y, matrices[sig]) for x, y, sig in half) for half in graph]


def frame_counts(edges, naming, shift):
    return [
        pack_unpack(sum(matrix[naming[x]][naming[y]] for x, y, matrix in half), shift)
        for half in edges
    ]


def scale_means(means):
    scale = lcm(*(x.denominator for half in means for x in half))
    return scale, [[int(x*scale) for x in half] for half in means]


def select(counts, scale, baselines):
    early, late = counts
    best = max(range(12), key=lambda r: early[r]*scale - baselines[0][r])
    return best, early[best]*scale - baselines[0][best], late[best]*scale - baselines[1][best]


def evaluate(edges, identity, blocks, shift, scale, baselines, seed, draws):
    observed = frame_counts(edges, identity, shift)
    setting, early, late = select(observed, scale, baselines)
    hits = 1
    freq = Counter()
    digest = hashlib.sha256()
    for naming in screen.draws(len(identity), seed, draws, blocks):
        lookup = [naming[v] for v in identity]
        scores = frame_counts(edges, lookup, shift)
        idx, _, test = select(scores, scale, baselines)
        freq[idx] += 1
        hits += test >= late
        digest.update((",".join(str(x) for group in scores for x in group)+"\n").encode())
    return {
        "seed": seed, "draws": draws, "counts": observed, "selected": setting,
        "excess_counts": [str(Fraction(x, scale)) for x in (early, late)],
        "tail_numerator": hits, "role_frequencies": [freq[r] for r in range(12)],
        "called": min(map(len, edges)) >= 8 and min(early, late) > 0 and 20*hits <= draws+1,
        "all_scores_sha256": digest.hexdigest(),
    }


def within_support(blocks, n, rng):
    naming = [-1] * n
    for block in blocks:
        for x, y in zip(block, rng.sample(block, len(block))):
            naming[x] = y
    return naming


def plant(edges, blocks, setting, shift, scale, baselines, rng):
    n = sum(map(len, blocks))
    positive = within_support(blocks, n, rng)
    null = within_support(blocks, n, rng)
    swaps = [p for block in blocks for p in combinations(block, 2)]
    support = [set(block) for block in blocks]
    bit = 1 << (setting*shift)
    counts = [sum(bool(matrix[positive[x]][positive[y]] & bit) for x, y, matrix in half) for half in edges]
    start = counts.copy()

    affected = [[[] for _ in range(n)] for _ in edges]
    for g, half in enumerate(edges):
        for i, (x, y, _) in enumerate(half):
            affected[g][x].append(i)
            affected[g][y].append(i)

    def preference(pair):
        a = (pair[0]*scale - baselines[0][setting])*len(edges[1])
        b = (pair[1]*scale - baselines[1][setting])*len(edges[0])
        return min(a, b), a+b

    objective = preference(counts)
    accepted = 0
    for _ in range(PLANT_STEPS):
        a, b = rng.choice(swaps)
        update = counts.copy()
        for g, incident in enumerate(affected):
            for i in set(incident[a]).union(incident[b]):
                x, y, matrix = edges[g][i]
                moved_x = b if x == a else a if x == b else x
                moved_y = b if y == a else a if y == b else y
                before = bool(matrix[positive[x]][positive[y]] & bit)
                after = bool(matrix[positive[moved_x]][positive[moved_y]] & bit)
                update[g] += after - before
        next_objective = preference(update)
        if next_objective > objective:
            accepted += 1
            counts = update
            objective = next_objective
            positive[a], positive[b] = positive[b], positive[a]
    assert [sum(bool(matrix[positive[x]][positive[y]] & bit) for x, y, matrix in h) for h in edges] == counts
    for naming in (positive, null):
        assert all({naming[v] for v in block} == block for block in support)
    return positive, null, start, counts, accepted


def run(utc):
    start = time.perf_counter()
    palette, graph, named_blocks = typed_graph()
    n = len(palette)
    blocks = list(named_blocks.values())
    shift = max(map(len, graph)).bit_length()
    matrices = make_comparisons(graph, palette, shift)
    means, alias = means_and_aliases(graph, blocks, matrices, shift)
    scale, baselines = scale_means(means)
    edges = matrices_for_edges(graph, matrices)
    controls = []
    for i in range(32):
        setting = 5*i % 12
        pos, null, before, after, accepted = plant(edges, blocks, setting, shift, scale, baselines, random.Random(42830000+i))
        arms = {
            arm: evaluate(edges, rename, blocks, shift, scale, baselines, seed+i, CONTROL_DRAWS)
            for arm, rename, seed in (("positive", pos, 42831000), ("null", null, 42832000))
        }
        controls.append({
            "index": i, "setting": setting, "positive_naming": pos, "null_naming": null,
            "planted_start_counts": before, "planted_final_counts": after, "accepted_swaps": accepted, **arms,
        })
    eye = evaluate(edges, range(n), blocks, shift, scale, baselines, 42814001, 9999)
    positive = sum(case["positive"]["called"] for case in controls)
    null = sum(case["null"]["called"] for case in controls)
    qualified = positive >= 24 and null <= 2
    print(f"Frames: {positive}/32 positives, {null}/32 nulls; Eye setting {eye['selected']}, "
          f"tail {eye['tail_numerator']}/10000, called {eye['called'] and qualified}", flush=True)
    screen.write_receipt("frames", {
        "utc_start": utc, "script_sha256": screen.sha(Path(__file__)), "palette": palette, "settings": SETTINGS,
        "orientation_signatures": graph, "blocks": [{"support": s, "vertices": b} for s, b in named_blocks.items()],
        "means": [list(map(str, row)) for row in means], "alias_classes": alias, "eye": eye,
        "controls": controls, "positive_calls": positive, "null_calls": null, "qualified": qualified,
    }, start)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="timestamp from date -u")
    run(parser.parse_args().utc)
