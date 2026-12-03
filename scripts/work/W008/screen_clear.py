#!/usr/bin/env python3
"""Screen two visible Clear labels using repeated-pair intervals."""

import csv
import hashlib
import io
import itertools
import json
import random
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "data/derived/trigrams.csv"
OUTPUT = ROOT / "results/work/W008"
BODY_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
CSV_NAMES = {
    ("east" if name[0] == "E" else "west") + name[1:]: name
    for name in BODY_NAMES
}
DIRECTIONS = {"forward": 1, "reverse": -1}
SEED = 20261203008
NULL_REPLICATES = 199
MAX_PROPOSALS = 1000


def load_bodies():
    raw = INPUT.read_bytes()
    panels = {name: [] for name in BODY_NAMES}
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8"))):
        panel = panels[CSV_NAMES[row["message"]]]
        value = int(row["value"])
        assert int(row["index"]) == len(panel)
        assert value == int(row["digits_base5"], 5)
        panel.append(value)
    assert sum(map(len, panels.values())) == 1036
    bodies = {name: panel[1:] for name, panel in panels.items()}
    assert all(body[0] == 66 for body in bodies.values())
    assert all(a != b for body in bodies.values() for a, b in zip(body, body[1:]))
    return bodies, hashlib.sha256(raw).hexdigest()


def candidate_menu(labels):
    pairs = list(itertools.combinations(labels, 2))
    memberships = dict.fromkeys(labels, 0)
    for index, (first, second) in enumerate(pairs):
        memberships[first] |= 1 << index
        memberships[second] |= 1 << index
    return pairs, memberships


def scan_intervals(bodies, memberships, menu_size, step):
    survivors = (1 << menu_size) - 1
    rejections = []
    for name, body in bodies.items():
        oriented = body[::step]
        coordinates = range(len(body))[::step]
        starts = {}
        for later, pair in enumerate(zip(oriented, oriented[1:])):
            earlier_starts = starts.setdefault(pair, [])
            for earlier in earlier_starts:
                # A marker keeps this pair-setting alive if it occurs anywhere
                # in the closed interval, including either occurrence's endpoints.
                hit = 0
                for label in oriented[earlier : later + 2]:
                    hit |= memberships[label]
                rejected = survivors & ~hit
                if rejected:
                    rejections.append(
                        (rejected, (name, coordinates[earlier], coordinates[later], *pair))
                    )
                    survivors &= hit
                if not survivors:
                    return survivors, rejections
            earlier_starts.append(later)
    return survivors, rejections


def save_witnesses(pairs, evaluations):
    with (OUTPUT / "witnesses.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            ("direction", "marker_1", "marker_2", "decision", "body",
             "first_body_cell", "second_body_cell", "first_label", "second_label")
        )
        for direction, (survivors, rejections) in evaluations.items():
            witnesses = {}
            for rejected, witness in rejections:
                while rejected:
                    bit = rejected & -rejected
                    witnesses[bit.bit_length() - 1] = witness
                    rejected ^= bit
            for index, pair in enumerate(pairs):
                if survivors & (1 << index):
                    writer.writerow((direction, *pair, "pass", "", "", "", "", ""))
                else:
                    writer.writerow((direction, *pair, "reject", *witnesses[index]))


def shuffle_bodies(bodies, rng):
    shuffled = {}
    proposals = 0
    for name, body in bodies.items():
        for _ in range(MAX_PROPOSALS):
            proposal = body.copy()
            rng.shuffle(proposal)
            proposals += 1
            if all(a != b for a, b in zip(proposal, proposal[1:])):
                assert sorted(proposal) == sorted(body)
                shuffled[name] = proposal
                break
        else:
            raise RuntimeError(f"No adjacent-double-free proposal for {name}")
    return shuffled, proposals


def main():
    start = time.perf_counter()
    bodies, digest = load_bodies()
    labels = sorted({label for body in bodies.values() for label in body})
    assert len(labels) == 83
    pairs, memberships = candidate_menu(labels)
    assert len(pairs) == 3403
    evaluations = {
        direction: scan_intervals(bodies, memberships, len(pairs), step)
        for direction, step in DIRECTIONS.items()
    }
    forward = evaluations["forward"][0]
    assert forward == evaluations["reverse"][0]
    eye_pairs = [pair for index, pair in enumerate(pairs) if forward & (1 << index)]
    OUTPUT.mkdir(parents=True, exist_ok=True)
    save_witnesses(pairs, evaluations)

    rng = random.Random(SEED)
    null_runs = []
    for _ in range(NULL_REPLICATES):
        shuffled, proposals = shuffle_bodies(bodies, rng)
        forward, _ = scan_intervals(shuffled, memberships, len(pairs), 1)
        reverse, _ = scan_intervals(shuffled, memberships, len(pairs), -1)
        assert forward == reverse
        null_runs.append({"surviving_pairs": bin(forward).count("1"), "proposals": proposals})

    tail = sum(run["surviving_pairs"] >= len(eye_pairs) for run in null_runs)
    receipt = {
        "input": str(INPUT.relative_to(ROOT)),
        "input_sha256": digest,
        "body_lengths": {name: len(body) for name, body in bodies.items()},
        "labels": labels,
        "marker_pairs_per_direction": len(pairs),
        "directions": list(DIRECTIONS),
        "hidden_initial_data_codes": [0, 1],
        "distinct_predicate_evaluations_per_packet": len(pairs) * len(DIRECTIONS),
        "settings_with_prefix_aliases_per_packet": len(pairs) * len(DIRECTIONS) * 2,
        "eye_surviving_pairs": eye_pairs,
        "null_seed": SEED,
        "null_replicates": null_runs,
        "null_at_least_eye": tail,
        "null_upper_tail_plus_one": (tail + 1) / (len(null_runs) + 1),
        "elapsed_seconds": time.perf_counter() - start,
    }
    (OUTPUT / "screen.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(f"{len(eye_pairs)}/{len(pairs)} Eye pairs pass both directions")
    print(f"{tail}/{len(null_runs)} null packets tie or exceed the Eyes")
    print(f"Screen runtime {receipt['elapsed_seconds']:.3f}s")


if __name__ == "__main__":
    main()
