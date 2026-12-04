"""Tighten the Finnish copied-verse no-double probability with pair intersections."""

import argparse
import json
import math
import os
import random
import struct
import subprocess
import time
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path

from copied_sources import GROUPS, max_lengths
from copies import ORIGINS, qualify_origins
from screen import GENERATED, RESULTS, WIDTH, dump, pin, read_protocol, utc
from source_null import BOOKS, normalize, pack_ints

SEED = 20271203224
WALL_LIMIT = 480
PREFIX = 24
BYTE_POPCOUNT = bytes(bin(i).count("1") for i in range(256))


def population(mask):
    return sum(mask.to_bytes((mask.bit_length() + 7) // 8, "little").translate(BYTE_POPCOUNT))


def compile_counter():
    source = Path(__file__).with_suffix(".c")
    binary = GENERATED / "source_pair_counter"
    subprocess.run(["cc", "-std=c17", "-Wall", "-Wextra", "-Werror", "-O3", str(source), "-o", str(binary)],
                   check=True, env={**os.environ, "TMPDIR": str(GENERATED)}, timeout=60)
    return binary, pin(source.read_bytes())


def bitsets(segments, lengths, steps):
    size = sum(map(len, segments))
    word_count = (size + 63) // 64
    deltas = set(step for trace in steps for step in trace)
    by_delta = {delta: bytearray(word_count * 8) for delta in deltas}
    valid = dict.fromkeys(lengths, 0)
    start = 0
    for segment in segments:
        for i, (a, b) in enumerate(zip(segment, segment[1:]), start):
            diff = (a - b) % WIDTH
            if diff in by_delta:
                by_delta[diff][i // 8] |= 1 << (i % 8)
        for length in lengths:
            count = max(0, len(segment) - length + 1)
            valid[length] |= ((1 << count) - 1) << start
        start += len(segment)
    masks = {diff: int.from_bytes(data, "little") for diff, data in by_delta.items()}
    observations = []
    for trace in steps:
        union = 0
        values = {}
        for i, step in enumerate(trace, 0):
            if i >= PREFIX:
                union |= masks[step] >> i
            if i + 2 in valid:
                values[i + 2] = valid[i + 2] & ~union
        observations.append([values[length] for length in lengths])
    return [population(valid[length]) for length in lengths], observations, word_count


def serialize(data, words):
    header = pack_ints(len(data), len(data[0]), words)
    return header + b"".join(mask.to_bytes(8 * words, "little") for row in data for mask in row)


def read_pairs(binary, width, count, timeout, data=None, path=None):
    if path is None:
        packed = subprocess.run([str(binary)], input=data, capture_output=True, check=True, timeout=timeout).stdout
    else:
        with path.open("rb") as stream:
            packed = subprocess.run([str(binary)], stdin=stream, stdout=subprocess.PIPE,
                                    check=True, timeout=timeout).stdout
    pairs = list(struct.iter_unpack(f"<{width}I", packed))
    assert len(pairs) == math.comb(count, 2)
    return pairs, packed


def max_tree(edges):
    size = len(edges)
    unused = set(range(size))
    frontier = [0] * size
    parents = [None] * size
    selected = []
    while unused:
        current = min(unused, key=lambda node: (-frontier[node], node))
        unused.remove(current)
        if parents[current] is not None:
            selected.append([parents[current], current, frontier[current]])
        for node in unused:
            if edges[current][node] > frontier[node] or parents[node] is None:
                frontier[node] = edges[current][node]
                parents[node] = current
    assert len(selected) == size - 1
    return sum(edge[2] for edge in selected), selected


def interval(event_counts, pair_values, total):
    assert all(0 <= n <= total for n in event_counts)
    size = len(event_counts)
    weights = [[0] * size for _ in range(size)]
    for (a, b), count in zip(combinations(range(size), 2), pair_values):
        assert 0 <= count <= min(event_counts[a], event_counts[b])
        weights[a][b] = weights[b][a] = count
    assert len(pair_values) == math.comb(size, 2)
    mst, chosen = max_tree(weights)
    first_moment = sum(event_counts)
    second_moment = first_moment + 2 * sum(pair_values)
    lower = max(Fraction(max(event_counts), total), Fraction(first_moment ** 2, total * second_moment)) if first_moment else Fraction(0)
    upper = Fraction(min(first_moment - mst, total), total)
    assert lower <= upper
    return lower, upper, mst, chosen, first_moment, second_moment


def qualify(binary):
    tiny = [[first, second] for first in range(16) for second in range(16)]
    pairs, _ = read_pairs(binary, len(tiny[0]), len(tiny), 15, data=serialize(tiny, 1))
    assert pairs == [tuple(population(a & b) for a, b in zip(left, right)) for left, right in combinations(tiny, 2)]
    rng = random.Random(SEED)
    for i in range(128):
        events = [{x for x in range(19) if rng.getrandbits(1)} for _ in range(5 + (i % 5))]
        lower, upper, *_ = interval(list(map(len, events)), [len(a & b) for a, b in combinations(events, 2)], 19)
        assert lower <= Fraction(len(set.union(*events)), 19) <= upper
    return {"exhaustive_tiny_mask_pairs": len(pairs), "explicit_event_unions": 128}


def local_replay(segment, lengths, left, right):
    by_label = defaultdict(list)
    for t, (a, b) in enumerate(zip(segment, segment[1:])):
        by_label[(a - b) % WIDTH].append(t)
    hits = {label: sum(1 << location for location in locations) for label, locations in by_label.items()}
    prospective = []
    for trace in (left, right):
        candidate = {length: (1 << max(0, len(segment) - length + 1)) - 1 for length in lengths}
        remaining = set(lengths)
        for i, step in reversed(list(enumerate(trace))):
            if i < PREFIX:
                break
            if i + 2 in candidate:
                remaining.discard(i + 2)
            active = (length for length in lengths if length not in remaining)
            for length in active:
                candidate[length] &= ~(hits.get(step, 0) >> i)
        prospective.append(candidate)
    return [population(prospective[0][length] & prospective[1][length]) for length in lengths]


def independent_replay(segments, lengths, steps, pairs):
    rng = random.Random(SEED + 1)
    selected = {(0, 18), (391, 409), (0, 391), (18, 409)}
    while len(selected) < 64:
        selected.add(tuple(sorted(rng.sample(range(len(steps)), 2))))
    catalogue = {key: counts for key, counts in zip(combinations(range(len(steps)), 2), pairs) if key in selected}
    for (a, b), counts in catalogue.items():
        observed = [0] * len(lengths)
        for segment in segments:
            literal = local_replay(segment, lengths, steps[a], steps[b])
            observed = [u + v for u, v in zip(observed, literal)]
        assert tuple(observed) == counts, (a, b, observed, counts)
    return len(catalogue)


def run():
    started = utc()
    timer = time.perf_counter()
    deadline = timer + WALL_LIMIT
    protocol = read_protocol(b"### Follow-up 10 ")
    binary, source = compile_counter()
    controls = qualify(binary)
    book = BOOKS["fi"].read_bytes()
    original = json.loads((RESULTS / "source_null_fast.json").read_bytes())
    assert pin(book) == original["inputs"][str(BOOKS["fi"].relative_to(BOOKS["fi"].parents[2]))]
    archived = (GENERATED / "source_window_counts_fast.json").read_bytes()
    assert pin(archived) == {key: original["bulk"][key] for key in ("bytes", "sha256")}
    archive = json.loads(archived)
    registered = archive["rows"]["fi:letters"]["rows"][0]
    segments = normalize(book, "fi", False)
    lengths = max_lengths(GROUPS["five_starts"])
    selected = [archive["lengths"].index(length) for length in lengths]
    phases = list(qualify_origins(max(lengths)).values())
    steps = [[(b - a) % WIDTH for a, b in zip(phase, phase[1:])] for phase in phases]
    denoms, masks, words = bitsets(segments, lengths, steps)
    assert denoms == [registered[0][i] for i in selected]
    marginals = [[population(mask) for mask in row] for row in masks]
    width = len(archive["lengths"])
    assert marginals == [[row[width + i] for i in selected] for row in registered[1]]
    input_path = GENERATED / "source_pair_masks.bin"
    with input_path.open("wb") as stream:
        stream.write(pack_ints(len(steps), len(lengths), words))
        for mask_row in masks:
            for mask in mask_row:
                stream.write(mask.to_bytes(words * 8, "little"))
    try:
        pairs, packed = read_pairs(binary, len(lengths), len(steps), max(0.01, deadline - time.perf_counter()),
                                   path=input_path)
    except subprocess.TimeoutExpired:
        outcome = {"status": "UNKNOWN: counter cap"}
    else:
        controls["independent_source_pairs"] = independent_replay(segments, lengths, steps, pairs)
        lower, upper, tree, edges, first, second = interval(list(map(math.prod, marginals)),
                                                             list(map(math.prod, pairs)), math.prod(denoms))
        target = GENERATED / "source_pair_counts.bin"
        target.write_bytes(packed)
        outcome = {"status": "complete", "clock_pairs": len(pairs), "denominator": math.prod(denoms),
                   "probability": [float(lower), float(upper)], "exact_fractions": [str(lower), str(upper)],
                   "max_tree_weight": tree, "max_tree_edges": edges, "first_moment_numerator": first,
                   "second_moment_numerator": second, "counts": {"name": target.name, **pin(packed)}}
    print(dump(RESULTS / "source_pairs.json", {"started": started, "ended": utc(), "seconds": time.perf_counter() - timer,
               "protocol": pin(protocol), "book": pin(book), "native_source": source, "group_maxima": lengths,
               "clock_count": len(ORIGINS), "controls": controls, **outcome}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run",))
    parser.parse_args()
    run()
