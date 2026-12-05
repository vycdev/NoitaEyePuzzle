"""Directed same-pupil relations under one common compass transform."""

import argparse
import hashlib
import random
import time
from collections import Counter
from fractions import Fraction
from pathlib import Path

import followups
import frames
import screen


N_SETTINGS = 24
N_DRAWS = 1999


def transformations():
    return [
        (0,) + tuple(1+(sign*(v-1)+turns) % 4 for v in range(1, 5))
        for sign in (1, -1) for turns in range(4)
    ]


def lookup_table(palette, shift):
    digits = [screen.digits(label) for label in palette]
    transforms = transformations()
    return [
        [
            sum(
                1 << (shift*(3*i + r))
                for i, transform in enumerate(transforms) for r in range(3)
                if transform[x[r]] == y[r]
            )
            for y in digits
        ]
        for x in digits
    ]


def unpack(mask, shift):
    return tuple((mask >> (shift*j)) & ((1 << shift)-1) for j in range(N_SETTINGS))


def expectations(graph, table, blocks, shift):
    membership = {v: i for i, block in enumerate(blocks) for v in block}
    probability = {}
    for i, a_block in enumerate(blocks):
        for j, b_block in enumerate(blocks):
            total = Counter(table[x][y] for x in a_block for y in b_block if x != y)
            n = sum(total.values())
            if not n:
                continue
            flags = [0] * N_SETTINGS
            for mask, w in total.items():
                for rank, match in enumerate(unpack(mask, shift)):
                    flags[rank] += match*w
            probability[i, j] = [Fraction(k, n) for k in flags]
    return [
        [sum(probability[membership[x], membership[y]][t] for x, y in half) for t in range(N_SETTINGS)]
        for half in graph
    ]


def get_counts(graph, table, mapping, shift):
    return [unpack(sum(table[mapping[x]][mapping[y]] for x, y in half), shift) for half in graph]


def selector(counts, scale, baseline):
    s = max(range(N_SETTINGS), key=lambda k: counts[0][k]*scale-baseline[0][k])
    return s, counts[1][s]*scale-baseline[1][s]


def evaluate(graph, table, naming, shift, scale, baseline, blocks, seed, draws):
    obs = get_counts(graph, table, naming, shift)
    setting, target = selector(obs, scale, baseline)
    hits = 1
    roles = Counter()
    digest = hashlib.sha256()
    for draw in screen.draws(len(naming), seed, draws, blocks):
        scores = get_counts(graph, table, [draw[v] for v in naming], shift)
        r, s = selector(scores, scale, baseline)
        hits += s >= target
        roles[r] += 1
        digest.update((",".join(map(str, scores[0]+scores[1]))+"\n").encode())
    return {
        "seed": seed, "draws": draws, "counts": obs, "setting": setting, "tail_numerator": hits,
        "selection_frequency": [roles[r] for r in range(N_SETTINGS)], "all_scores_sha256": digest.hexdigest(),
    }


def compare(graph, table, naming, shift, scale, baseline, blocks, means, seeds, draws):
    outputs = [
        evaluate(graph, table, naming, shift, scale, baseline, stratum, seed, draws)
        for stratum, seed in zip((None, blocks), seeds)
    ]
    chosen = outputs[0]["setting"]
    counts = outputs[0]["counts"]
    excess = [[counts[g][chosen]-means[arm][g][chosen] for g in range(2)] for arm in range(2)]
    called = (min(map(len, graph)) >= 8 and all(min(vals)>0 for vals in excess) and
              all(20*arm["tail_numerator"] <= draws+1 for arm in outputs))
    return {
        "uniform": outputs[0], "stratified": outputs[1], "called": called,
        "selected_excess_by_arm": [list(map(str, row)) for row in excess],
    }


def run(utc):
    start = time.perf_counter()
    palette, graph, _, _ = screen.digraph()
    shift = max(map(len, graph)).bit_length()
    table = lookup_table(palette, shift)
    unique_mask = {table[a][b] for a in range(len(palette)) for b in range(len(palette)) if a != b}
    aliases = {}
    for j in range(N_SETTINGS):
        signature = tuple((mask >> (j*shift)) & 1 for mask in sorted(unique_mask))
        aliases.setdefault(signature, []).append(j)
    degree_blocks = list(followups.degree_blocks(graph, len(palette)).values())
    means = [expectations(graph, table, blocks, shift) for blocks in ([list(range(len(palette)))], degree_blocks)]
    scale, baseline = frames.scale_means(means[0])
    edges = [tuple((a, b, table) for a, b in half) for half in graph]
    controls = []
    for i in range(32):
        setting = 5*i % N_SETTINGS
        p, q, before, after, accepted = frames.plant(edges, degree_blocks, setting, shift, scale,
                                                    baseline, random.Random(42840000+i))
        row = {
            "index": i, "plant_setting": setting, "positive_naming": p, "null_naming": q,
            "planted_before": before, "planted_after": after, "accepted_swaps": accepted,
        }
        for arm, naming, seeds in (("positive", p, (42841000+i, 42843000+i)), ("null", q, (42842000+i, 42844000+i))):
            row[arm] = compare(graph, table, naming, shift, scale, baseline, degree_blocks, means, seeds, N_DRAWS)
        controls.append(row)
    eye = compare(graph, table, list(range(len(palette))), shift, scale, baseline, degree_blocks,
                  means, (42816001, 42816002), 9999)
    positive = sum(c["positive"]["called"] for c in controls)
    null = sum(c["null"]["called"] for c in controls)
    qualified = positive >= 24 and null <= 2
    print(f"Compass: {positive}/32 positives, {null}/32 nulls; Eye setting {eye['uniform']['setting']}, "
          f"tails {eye['uniform']['tail_numerator']}, {eye['stratified']['tail_numerator']} / 10000.", flush=True)
    screen.write_receipt("compass", {
        "utc_start": utc, "script_sha256": screen.sha(Path(__file__)), "transforms": transformations(),
        "aliases": list(aliases.values()), "degree_blocks": degree_blocks,
        "means": [[list(map(str, half)) for half in arm] for arm in means],
        "eye": eye, "controls": controls, "positive_calls": positive, "null_calls": null, "qualified": qualified,
    }, start)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="timestamp from date -u")
    run(parser.parse_args().utc)
