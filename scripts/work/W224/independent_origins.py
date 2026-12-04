"""Check independent per-panel mounting origins without identifying a key."""

import argparse
import os
import random
import subprocess
import time
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

import independent
from copies import ATLAS, ORIGINS, qualify_origins
from screen import GENERATED, read_protocol, RESULTS, ROOT, SHORT, WIDTH, dump, pin, read_inputs, utc
from trial import atlas_rows
from framing import extract_geometry, rendered_rows

SEED = 20264203224
STARTS = 391
FULL_DOMAIN = (1 << STARTS) - 1


def compile_counter():
    source = Path(__file__).with_suffix(".c")
    binary = GENERATED / "independent_origins"
    subprocess.run(["cc", "-std=c17", "-Wall", "-Wextra", "-Werror", "-O3", str(source), "-o", str(binary)],
                   check=True, env={**os.environ, "TMPDIR": str(GENERATED)}, timeout=60)
    return binary, pin(source.read_bytes())


def run_counter(binary, cases):
    def serialize(row):
        return " ".join(map(str, row))

    lines = [str(len(cases))]
    for width, ids, left, right in cases:
        lines.append(serialize((width, len(left), len(ids))))
        lines.append(serialize(ids))
        lines.extend(serialize(row) for row in left)
        lines.extend(serialize(row) for row in right)
    data = subprocess.run([str(binary)], input=("\n".join(lines) + "\n").encode("ascii"), check=True,
                          stdout=subprocess.PIPE, timeout=120).stdout
    assert len(data) == sum(len(left) ** 2 for _, _, left, _ in cases)
    return data


def partition(values):
    ids = {value: i for i, value in enumerate(dict.fromkeys(values))}
    return [ids[value] for value in values]


def oracle(ids, left, right, width):
    """Exhaust all retained subsets of the aligned word, independent of frequencies."""
    size = len(ids)
    for kept in sorted(range(1 << size), key=lambda mask: -bin(mask).count("1")):
        chosen = defaultdict(set)
        for i, group in enumerate(ids):
            if kept & (1 << i):
                chosen[group].add((right[i] - left[i]) % width)
        if max(map(len, chosen.values()), default=0) <= 1:
            return size - bin(kept).count("1")
    raise AssertionError("Empty alignment must be compatible")


def qualify_counter(binary):
    rng = random.Random(SEED)
    cases = []
    expected = []
    for width in (5, 7):
        for i in range(128):
            cells = 2 + i % 7
            labels = [rng.randrange(4) for _ in range(cells)]
            left, right = [[[rng.randrange(width) for _ in range(cells)] for _ in range(3)] for _ in range(2)]
            ids = partition(labels)
            cases.append((width, ids, left, right))
            expected.extend(oracle(ids, a, b, width) for a, b in product(left, right))
    truth_controls = []
    for case in range(24):
        sign = (-1, 1)[case % 2]
        left_at, right_at = 15 + case, 378 + case
        chart = rng.sample(range(WIDTH), WIDTH)
        origins = [(rng.randrange(23), rng.randrange(17), rng.randrange(WIDTH)) for _ in range(2)]
        walks = [[(delta + independent.displacement(start + i + case % 2, 1, sign, h, k)) % WIDTH
                  for i in range(44)] for start, (h, k, delta) in zip((left_at, right_at), origins)]
        assert origins[0] != origins[1]
        original = [rng.randrange(WIDTH) for _ in range(44)]
        for changes in (0, 1, 2):
            mutated = original.copy()
            for i in rng.sample(range(len(original)), changes):
                mutated[i] = (mutated[i] + rng.randrange(1, WIDTH)) % WIDTH
            labels_a = [chart[(p + offset) % WIDTH] for p, offset in zip(original, walks[0])]
            labels_b = [chart[(p + offset) % WIDTH] for p, offset in zip(mutated, walks[1])]
            ids = partition(list(zip(labels_a, labels_b)))
            cases.append((WIDTH, ids, walks[:1], walks[1:]))
            truth_controls.append(changes)
    outputs = run_counter(binary, cases)
    assert outputs[:len(expected)] == bytes(expected)
    planted_checks = list(zip(truth_controls, outputs[len(expected):]))
    assert all(loss <= changes for changes, loss in planted_checks)
    return {"exhaustive_windows": 256, "exhaustive_origin_pairs": len(expected),
            "supplied_chart_pairs": 24, "supplied_control_outcomes": sorted(Counter(planted_checks).items())}


def indices(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def relation(loss_matrix, threshold):
    forward, reverse = [], [0] * STARTS
    for a in range(STARTS):
        value = 0
        for b, loss in enumerate(loss_matrix[a * STARTS:(a + 1) * STARTS]):
            if loss <= threshold:
                value |= 1 << b
                reverse[b] |= 1 << a
        forward.append(value)
    return forward, reverse


def connect(windows, data, threshold):
    pairs = {}
    for (_, a, _, b, _, _), loss_matrix in zip(windows, data):
        forward, reverse = relation(loss_matrix, threshold)
        if (a, b) in pairs:
            old_forward, old_reverse = pairs[a, b]
            forward = [old & new for old, new in zip(old_forward, forward)]
            reverse = [old & new for old, new in zip(old_reverse, reverse)]
        pairs[a, b] = forward, reverse
    return pairs


def capacity(pairs):
    domains = {v: FULL_DOMAIN for edge in pairs for v in edge}
    rounds = 0
    while True:
        reduced = domains.copy()
        for (a, b), (forward, reverse) in pairs.items():
            reduced[a] &= sum(1 << i for i in indices(domains[a]) if forward[i] & domains[b])
            reduced[b] &= sum(1 << i for i in indices(domains[b]) if reverse[i] & domains[a])
        rounds += 1
        if reduced == domains or not all(reduced.values()):
            break
        domains = reduced
    return {"remaining": {SHORT[v]: bin(mask).count("1") for v, mask in reduced.items()},
            "empty": not all(reduced.values()), "rounds": rounds,
            "supported_pair_counts_before_propagation": {
                f"{SHORT[a]}-{SHORT[b]}": sum(bin(row).count("1") for row in forward)
                for (a, b), (forward, _reverse) in pairs.items()}}


def phase_cases(raw, panels, registrations):
    physical = [extract_geometry(rendered_rows(panel)) for panel in panels]
    assert physical == raw
    relabel = dict(zip(range(125), random.Random(SEED + 1).sample(range(125), 125)))
    phase_table = qualify_origins(max(map(len, raw)) - 1)
    cases, repeats = [], {}
    for sign in (1, -1):
        trajectories = [phase_table[origin] for origin in ORIGINS if origin[0] == sign]
        assert len(trajectories) == STARTS
        for name, a, start_a, b, start_b, length in registrations:
            pairs = list(zip(raw[a][start_a + 1:start_a + length + 1],
                             raw[b][start_b + 1:start_b + length + 1]))
            groups = partition(pairs)
            by_geometry = [(physical[a][start_a + i + 1], physical[b][start_b + i + 1]) for i in range(length)]
            assert [(groups[i] == groups[j]) for i, j in product(range(length), repeat=2)] == [
                by_geometry[i] == by_geometry[j] for i, j in product(range(length), repeat=2)]
            assert partition([(relabel[x], relabel[y]) for x, y in pairs]) == groups
            repeats[name] = length - len(set(groups))
            cases.append((WIDTH, groups, [path[start_a:start_a + length] for path in trajectories],
                          [path[start_b:start_b + length] for path in trajectories]))
    return cases, repeats


def run():
    started = utc()
    timer = time.perf_counter()
    protocol = read_protocol(b"### Follow-up 3 ")
    binary, source = compile_counter()
    qualifications = qualify_counter(binary)
    atlas = ATLAS.read_bytes()
    registrations = atlas_rows(atlas.decode("utf-8"))
    _, raw, panels, inputs = read_inputs()
    cases, repeats = phase_cases(raw, panels, registrations)
    data = run_counter(binary, cases)
    matrices = [data[i:i + STARTS ** 2] for i in range(0, len(data), STARTS ** 2)]
    reports, window_counts = [], {}
    for sign, subset in ((1, matrices[:18]), (-1, matrices[18:])):
        survival = {}
        for (name, *_), matrix in zip(registrations, subset):
            histogram = Counter(matrix)
            survived = [sum(histogram[i] for i in range(threshold + 1)) for threshold in range(3)]
            survival[name] = survived
            if name not in window_counts:
                window_counts[name] = [0, 0, 0]
            window_counts[name] = [a + b for a, b in zip(window_counts[name], survived)]
        reports.append({"sign": sign, "survival": survival,
                        "early": [capacity(connect(registrations[:5], subset[:5], threshold))
                                  for threshold in range(3)],
                        "late": [capacity(connect(registrations[5:], subset[5:], threshold))
                                 for threshold in range(3)]})
    target = GENERATED / "independent_origin_bounds.bin"
    target.write_bytes(data)
    result = {"started": started, "ended": utc(), "seconds": time.perf_counter() - timer,
              "protocol": pin(protocol), "source": source, "atlas": pin(atlas), "inputs": inputs,
              "qualifications": qualifications, "per_window_signed_origin_pairs": 2 * STARTS ** 2,
              "total_checks": len(data), "window_counts": window_counts, "repeat_cells": repeats,
              "by_sign": reports, "bulk": {"path": str(target.relative_to(ROOT)), **pin(data)}}
    print(dump(RESULTS / "independent_origins.json", result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run",))
    parser.parse_args()
    run()
