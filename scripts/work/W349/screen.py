"""Frozen W349 octahedron projection screen. Run from the repository root."""

import argparse
import csv
import hashlib
import itertools
import json
import random
import re
import time
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
ATLAS_NOTE = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
MESSAGES = ROOT / "data/derived/messages.json"
TRIGRAMS = ROOT / "data/derived/trigrams.csv"
OUTPUT = ROOT / "results/work/W349/primary.json"
SYNTHETIC = ROOT / "generated/work_W349/synthetic_packets.json"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
NAMES = tuple(("east" if p[0] == "E" else "west") + p[1] for p in PANELS)
FACING = ("center", "up", "right", "down", "left")
SETTINGS = tuple(itertools.product(range(4), repeat=3))
NULL_SEED = 34901001
PLANT_SEED = 34902000
N_DRAWS = 399
N_PLANTS = 24
FRAME = 66

# Bit 0 is the center. +X, -X, +Y, -Y, +Z, -Z use bits 1 to 6.
DIAMONDS = ((5, 1, 6, 2), (4, 1, 3, 2), (5, 3, 6, 4))


def project(digits, turns):
    bits = 0
    for eye, diamond, turn in zip(digits, DIAMONDS, turns):
        vertex = diamond[(eye - 1 + turn) % 4] if eye else 0
        bits |= 1 << vertex
    return bits


def project_table():
    triples = tuple(itertools.product(range(5), repeat=3))
    table = [tuple(project(digits, turns) for digits in triples) for turns in SETTINGS]
    assert table[0][int("423", 5)] == (1 << 2) | (1 << 1) | (1 << 6)
    return table


def size_profile(row):
    return dict(sorted(Counter(Counter(row).values()).items()))


def partition_key(row):
    groups = defaultdict(list)
    for i, c in enumerate(row):
        groups[c].append(i)
    return tuple(sorted(tuple(group) for group in groups.values()))


def read_bodies():
    columns = {name: [] for name in NAMES}
    with TRIGRAMS.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            column = columns[row["message"]]
            assert int(row["index"]) == len(column)
            value = int(row["value"])
            assert value == int(row["digits_base5"], 5)
            column.append(value)
    packet = json.loads(MESSAGES.read_text(encoding="utf-8"))
    assert tuple(packet["orientation_labels"]) == FACING
    full = {}
    for panel, name in zip(PANELS, NAMES):
        values = columns[name]
        assert values == packet["messages"][name]["values"]
        assert values[1] == FRAME
        full[panel] = values
    return full


def read_windows():
    pattern = re.compile(
        r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)"
        r" \| (-?\d+) \| (\d+) \| \d+/\d+ \| (\d+) \|",
        re.MULTILINE,
    )
    windows = []
    for ident, a, lo, hi, b, j, k, shift, length, equals in pattern.findall(
        ATLAS_NOTE.read_text(encoding="utf-8")
    ):
        lo, hi, j, k, shift, length = map(int, (lo, hi, j, k, shift, length))
        assert hi - lo == k - j == length and j - lo == shift
        windows.append((ident, a, lo + 1, b, j + 1, length, int(equals)))
    assert [row[0] for row in windows] == [f"P{i:02d}" for i in range(1, 19)]
    return windows


def get_cells(windows, bodies):
    seen = set()
    splits = ([], [])
    coverage = []
    for i, (ident, a, start, b, target, length, atlas_equals) in enumerate(windows):
        split = splits[i >= 5]
        kept = 0
        equals = 0
        for delta in range(length):
            p, q = (a, start + delta), (b, target + delta)
            equals += bodies[p[0]][p[1]] == bodies[q[0]][q[1]]
            key = tuple(sorted((p, q)))
            if p == q or key in seen:
                continue
            seen.add(key)
            split.append((ident, *key))
            kept += 1
        assert equals == atlas_equals
        coverage.append({"window": ident, "all": length, "used": kept, "raw_equal_all": equals})
    return splits, coverage


def labels_for(bodies, cells):
    return [(bodies[p][x], bodies[q][y]) for _, (p, x), (q, y) in cells]


def relabelings(palette, count=N_DRAWS, seed=NULL_SEED):
    rng = random.Random(seed)
    identities = list(range(len(palette)))
    return [rng.sample(identities, len(identities)) for _ in range(count)]


def collision_index(classes):
    """List settings giving a class match for each pair of distinct palette indices."""
    size = len(classes[0])
    candidates = [[[] for _ in range(size)] for _ in range(size)]
    for setting, row in enumerate(classes):
        groups = defaultdict(list)
        for label, proj in enumerate(row):
            groups[proj].append(label)
        for group in groups.values():
            for left, right in itertools.combinations(group, 2):
                candidates[left][right].append(setting)
                candidates[right][left].append(setting)
    return candidates


def edge_counts(label_pairs, label_ids):
    return Counter(
        tuple(sorted((label_ids[left], label_ids[right])))
        for left, right in label_pairs if left != right
    )


def choose(counts):
    return max(range(len(SETTINGS)), key=counts.__getitem__)


def train(counts, rename, collisions):
    scores = [0] * len(SETTINGS)
    for (a, b), multiplicity in counts.items():
        for setting in collisions[rename[a]][rename[b]]:
            scores[setting] += multiplicity
    return scores


def confirm(counts, rename, mapping):
    return sum(
        multiplicity for (a, b), multiplicity in counts.items()
        if mapping[rename[a]] == mapping[rename[b]]
    )


def panel_disjoint(edges):
    return any(len(set(a + b)) == 4 for a, b in itertools.combinations(edges, 2))


def evaluate(bodies, splits, palette, classes, collisions, permutations, detail=False):
    label_ids = {label: i for i, label in enumerate(palette)}
    identity = range(len(palette))
    training_labels, holdout_labels = (labels_for(bodies, cells) for cells in splits)
    early, late = edge_counts(training_labels, label_ids), edge_counts(holdout_labels, label_ids)
    train_scores = train(early, identity, collisions)
    selected = choose(train_scores)
    mapping = classes[selected]
    gain = confirm(late, identity, mapping)
    evidence = defaultdict(lambda: {"used": 0, "raw_equal": 0, "gain": 0})
    holdout_bits = []
    for (ident, p, q), (a, b) in zip(splits[1], holdout_labels):
        success = a != b and mapping[label_ids[a]] == mapping[label_ids[b]]
        edge = evidence[f"{p[0]}/{q[0]}"]
        edge["used"] += 1
        edge["raw_equal"] += a == b
        edge["gain"] += success
        if detail:
            holdout_bits.append([ident, p, q, a == b, success])
    assert gain == sum(row["gain"] for row in evidence.values())
    support = panel_disjoint([tuple(e.split("/")) for e, v in evidence.items() if v["gain"]])
    null = []
    for rename in permutations:
        shuffled_train = train(early, rename, collisions)
        setting = choose(shuffled_train)
        null.append([setting, shuffled_train[setting], confirm(late, rename, classes[setting])])
    tail = 1 + sum(row[2] >= gain for row in null)
    result = {
        "setting": selected,
        "turns": SETTINGS[selected],
        "train_gains": train_scores if detail else None,
        "holdout_gains": [confirm(late, identity, c) for c in classes] if detail else None,
        "training_gain": train_scores[selected],
        "training_raw_equal": len(training_labels) - sum(early.values()),
        "training_distinct_label_pairs": len(early),
        "holdout_gain": gain,
        "holdout_raw_equal": len(holdout_labels) - sum(late.values()),
        "holdout_distinct_label_pairs": len(late),
        "holdout_by_panel_pair": dict(evidence),
        "panel_disjoint_support": support,
        "tail_numerator": tail,
        "tail_denominator": 1 + len(null),
        "called": tail * 20 <= (len(null) + 1) and support,
    }
    if detail:
        result.update(holdout_cells=holdout_bits, null_selected=null)
    else:
        result.pop("train_gains")
        result.pop("holdout_gains")
    return result


def atlas_components(splits, full):
    nodes = [(panel, i) for panel in PANELS for i in range(1, len(full[panel]))]
    parents = {node: node for node in nodes}

    def root(node):
        while node != parents[node]:
            parents[node] = parents[parents[node]]
            node = parents[node]
        return node

    for _, a, b in itertools.chain.from_iterable(splits):
        ar, br = root(a), root(b)
        parents[max(ar, br)] = min(ar, br)
    members = defaultdict(list)
    for node in nodes:
        members[root(node)].append(node)
    adj = defaultdict(set)
    forced = 0
    for panel, i in nodes:
        if i > 1:
            a, b = root((panel, i - 1)), root((panel, i))
            if a == b:
                forced += 1
            else:
                adj[a].add(b)
                adj[b].add(a)
    return members, adj, forced


def make_controls(index, palette, classes, keys, members, adj, full):
    rng = random.Random(PLANT_SEED + index)
    setting = (64 * index + 32) // 24
    groups = defaultdict(list)
    for label, c in zip(palette, classes[setting]):
        groups[c].append(label)
    charts = {}
    for panel in PANELS:
        chart = {}
        for group in groups.values():
            chart.update(zip(group, rng.sample(group, len(group))))
        charts[panel] = chart
    forbidden_at_head = {
        panel: next(k for k, v in chart.items() if v == FRAME) for panel, chart in charts.items()
    }
    latent = {}
    positive = {panel: [FRAME] * len(full[panel]) for panel in PANELS}
    for rep, nodes in sorted(members.items()):
        excluded = {latent[other] for other in adj[rep] if other in latent}
        excluded.update(forbidden_at_head[panel] for panel, i in nodes if i == 1)
        domain = [label for label in palette if label not in excluded]
        if not domain:
            return setting, None, None, None
        label = latent[rep] = rng.choice(domain)
        for panel, i in nodes:
            positive[panel][i] = charts[panel][label]
    for attempt in range(1, 257):
        shuffled = rng.sample(palette, len(palette))
        rename = dict(zip(palette, shuffled))
        if any(rename[values[1]] == FRAME for values in positive.values()):
            continue
        renamed_classes = dict(zip(shuffled, classes[setting]))
        wrong_key = partition_key([renamed_classes[c] for c in palette])
        if wrong_key in keys:
            continue
        wrong = {panel: [FRAME] + [rename[x] for x in values[1:]] for panel, values in positive.items()}
        return setting, positive, wrong, attempt
    return setting, positive, None, None


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(utc):
    start = time.perf_counter()
    table = project_table()
    full = read_bodies()
    windows = read_windows()
    splits, coverage = get_cells(windows, full)
    palette = sorted({v for values in full.values() for v in values[1:]})
    assert len(palette) == 83 and FRAME in palette
    classes = [tuple(row[v] for v in palette) for row in table]
    full_keys = {partition_key(row) for row in table}
    keys = {partition_key(row) for row in classes}
    collisions = collision_index(classes)
    permutations = relabelings(palette)
    members, adj, forced = atlas_components(splits, full)
    controls = []
    packets = []
    for i in range(N_PLANTS):
        setting, positive, wrong, attempts = make_controls(i, palette, classes, keys, members, adj, full)
        row = {"index": i, "plant_setting": setting, "wrong_class_attempts": attempts}
        if positive is not None and wrong is not None:
            chart = dict(zip(palette, classes[setting]))
            assert all(chart[a] == chart[b] for split in splits for a, b in labels_for(positive, split))
            for arm, bodies in (("positive", positive), ("wrong", wrong)):
                assert forced == sum(a == b for values in bodies.values() for a, b in zip(values, values[1:]))
                row[arm] = evaluate(bodies, splits, palette, classes, collisions, permutations)
            packets.append({"index": i, "positive": positive, "wrong": wrong})
        controls.append(row)
    eye = evaluate(full, splits, palette, classes, collisions, permutations, detail=True)
    profiles = {tuple(size_profile(row).items()) for row in table}
    assert len(profiles) == 1
    profile = next(iter(profiles))
    active_members = [len(nodes) for nodes in members.values() if len(nodes) > 1]
    SYNTHETIC.write_text(json.dumps(packets, separators=(",", ":")) + "\n", encoding="utf-8")
    result = {
        "utc_before_run": utc,
        "source_hashes": {str(path.relative_to(ROOT)): sha(path) for path in (ATLAS_NOTE, MESSAGES, TRIGRAMS, Path(__file__))},
        "nominal_settings": len(SETTINGS),
        "full_partition_count": len(full_keys),
        "observed_palette_partition_count": len(keys),
        "full_class_size_profile": dict(profile),
        "full_distinct_dot_count_profile": dict(sorted(Counter(bin(v).count("1") for v in set(table[0])).items())),
        "palette": palette,
        "palette_profiles": [size_profile(row) for row in classes],
        "class_masks_0_to_124": table,
        "case_seeds": [PLANT_SEED + i for i in range(N_PLANTS)],
        "regenerable_synthetic_sha256": sha(SYNTHETIC),
        "null_seed": NULL_SEED,
        "windows": coverage,
        "training_cells": len(splits[0]),
        "holdout_cells": len(splits[1]),
        "comparison_components_size_over_1": dict(sorted(Counter(active_members).items())),
        "forced_synthetic_doubles": forced,
        "body_lengths": {p: len(v) - 1 for p, v in full.items()},
        "eligible_controls": sum("wrong" in row for row in controls),
        "positive_calls": sum(row.get("positive", {}).get("called", False) for row in controls),
        "wrong_calls": sum(row.get("wrong", {}).get("called", False) for row in controls),
        "eye": eye,
        "controls": controls,
        "elapsed_seconds": time.perf_counter() - start,
    }
    OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    print({k: result[k] for k in (
        "full_partition_count", "observed_palette_partition_count", "full_class_size_profile",
        "training_cells", "holdout_cells", "forced_synthetic_doubles",
        "eligible_controls", "positive_calls", "wrong_calls", "elapsed_seconds",
    )})
    print({k: eye[k] for k in (
        "setting", "training_gain", "holdout_gain", "panel_disjoint_support", "tail_numerator", "called",
    )})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="UTC timestamp from date -u")
    run(parser.parse_args().utc)
