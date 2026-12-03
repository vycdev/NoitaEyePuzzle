"""Certify lower bounds on non-prose cells without retaining any shift or key."""

import hashlib
import json
import random
import time
from collections import Counter, defaultdict
from pathlib import Path
from string import ascii_lowercase, digits

from framing import FRAMES
from trial import ALPHABET, LETTERS, NOTE, PRIMARY_SEED, RANK, RECEIPTS, load_inputs, pin


OUTER, INNER = "MGICK", "MAGICK"
SIZE = len(ALPHABET)
PUNCTUATION = ".,;:!?\"'()-"
INVENTORIES = {
    "uppercase": LETTERS,
    "uppercase-punctuation": LETTERS + digits + PUNCTUATION,
    "case-flexible": LETTERS + digits + PUNCTUATION + "".join(c for c in ascii_lowercase if c in ALPHABET),
}
SUMS = tuple(sorted({(RANK[x] + RANK[y]) % SIZE for x in OUTER for y in INNER}))
SIGNED_SUMS = tuple(sorted({
    (sign_x * RANK[x] + sign_y * RANK[y]) % SIZE
    for sign_x in (-1, 1)
    for sign_y in (-1, 1)
    for x in OUTER
    for y in INNER
}))
OFFSETS = {"ring-sums": SUMS, "signed-ring-sums": SIGNED_SUMS, "all-offsets": tuple(range(SIZE))}
PARTITIONS = {
    "recorded": (5, 6, True),
    "swapped": (6, 5, True),
    "clock-only": (5, 6, False),
    "full-recorded": (32, 24, True),
    "full-swapped": (24, 32, True),
    "full-clock-only": (32, 24, False),
}


class Coverage:
    def __init__(self, inventory, shifts):
        rank_set = {RANK[letter] for letter in inventory}
        self.shifts_by_label = [
            tuple(shift for shift in shifts if (label - shift) % SIZE in rank_set)
            for label in range(SIZE)
        ]
        self.labels_by_shift = [
            frozenset((rank + shift) % SIZE for rank in rank_set)
            for shift in shifts
        ]
        # A forward union checks the reverse eligibility table independently.
        eligible = set().union(*self.labels_by_shift)
        assert eligible == {label for label, offsets in enumerate(self.shifts_by_label) if offsets}

    def minimum_outside(self, labels):
        counts = Counter(labels)
        support = Counter()
        for label, count in counts.items():
            for shift in self.shifts_by_label[label]:
                support[shift] += count
        reverse = len(labels) - max(support.values(), default=0)
        forward = min(
            sum(count for label, count in counts.items() if label not in compatible)
            for compatible in self.labels_by_shift
        )
        assert reverse == forward
        return reverse

    def placement_bound(self, labels):
        bad = [i for i, label in enumerate(labels) if not self.shifts_by_label[label]]
        first = {"encrypted_index": bad[0], "ciphertext_rank": labels[bad[0]]} if bad else None
        return {
            "outside_at_least": len(bad),
            "first_impossible": first,
            "longest_possible_run": max(b - a - 1 for a, b in zip([-1] + bad, bad + [len(labels)])),
        }


def partition_indices(labels, partition):
    clock, second, feedback = partition
    return [
        (t % clock, (labels[t - 1] if feedback else t) % second)
        for t in range(1, len(labels))
    ]


def split_groups(bodies, partition):
    groups = defaultdict(list)
    for name, labels in bodies.items():
        indices = partition_indices(labels, partition)
        for t, (key, label) in enumerate(zip(indices, labels[1:]), start=1):
            groups[key].append((name, t, label))
    return groups


def group_bound(groups, coverage, witness=True):
    total, incompatible, first = 0, 0, None
    for index_group, observations in sorted(groups.items()):
        amount = coverage.minimum_outside([rank for _, _, rank in observations])
        total += amount
        incompatible += bool(amount)
        if amount and first is None and witness:
            first = {"index_group": index_group, "outside_at_least": amount, "observations": observations}
    return {"outside_at_least": total, "incompatible_groups": incompatible, "first_incompatible_group": first}


def window_bounds(rows, coverage):
    lengths = (25, 34)
    result = {}
    for length in lengths:
        evaluated, positive, lowest = 0, 0, length
        for row in rows.values():
            keys = partition_indices(row, PARTITIONS["recorded"])
            for start in range(1, len(row) - length + 1):
                group = defaultdict(list)
                for t in range(start, start + length):
                    group[keys[t - 1]].append(row[t])
                floor = sum(coverage.minimum_outside(values) for values in group.values())
                evaluated += 1
                positive += bool(floor)
                lowest = min(lowest, floor)
        result[length] = {"windows": evaluated, "positive": positive, "minimum_outside": lowest}
    return result


def encode_control(source, partition_name, polarity):
    full = partition_name.startswith("full-")
    _, _, feedback = PARTITIONS[partition_name]
    clock = "MK" + OUTER * 6 if full else OUTER
    second = INNER * 4 if full else INNER
    if partition_name.endswith("swapped"):
        clock, second = second, clock
    encoded = []
    previous = 0
    for t, letter in enumerate(source):
        left = RANK[clock[t % len(clock)]]
        index = previous if feedback else t
        right = RANK[second[index % len(second)]]
        previous = (RANK[letter] + polarity[0] * left + polarity[1] * right) % SIZE
        encoded.append(previous)
    return encoded


def verify_controls(tables):
    strict_sum = tables["uppercase", "ring-sums"]
    strict_any = tables["uppercase", "all-offsets"]
    assert strict_sum.placement_bound([2, 55, 53]) == {
        "outside_at_least": 1,
        "first_impossible": {"encrypted_index": 1, "ciphertext_rank": 55},
        "longest_possible_run": 1,
    }
    assert strict_sum.placement_bound([2, 53])["outside_at_least"] == 0
    assert strict_sum.minimum_outside([2, 53]) == strict_any.minimum_outside([2, 53]) == 1
    assert strict_sum.minimum_outside([2, 2, 53, 53, 53]) == 2
    rng = random.Random(PRIMARY_SEED)
    samples = [[rng.randrange(SIZE) for _ in range(rng.randint(1, 8))] for _ in range(64)]
    for table in tables.values():
        for sample in samples:
            table.minimum_outside(sample)

    phrases = {
        "uppercase": "WE WALKED PAST THE OLD BRIDGE AND SAW A BOAT IN THE RIVER ",
        "uppercase-punctuation": "AAMULLA SAAVUIMME VANHALLE SILLALLE, KELLO 6. ",
        "case-flexible": "A calm child can make a bell. A child made a bell. ",
    }
    plant_count = 0
    for inventory_name, phrase in phrases.items():
        assert set(phrase) <= set(INVENTORIES[inventory_name])
        for frame, fixed_prefix in FRAMES.items():
            for mode, partition in PARTITIONS.items():
                for polarity in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                    label = "ring-sums" if polarity == (1, 1) else "signed-ring-sums"
                    table = tables[inventory_name, label]
                    preamble = [50, 66][:fixed_prefix]
                    raw = preamble + encode_control(phrase * 4, mode, polarity)
                    row = raw[fixed_prefix:]
                    assert table.placement_bound(row)["outside_at_least"] == 0
                    groups = split_groups({frame: row}, partition)
                    assert group_bound(groups, table)["outside_at_least"] == 0
                    assert group_bound(groups, tables[inventory_name, "all-offsets"])["outside_at_least"] == 0
                    plant_count += 1
    return {"supplied_key_plants": plant_count, "random_tiny_groups": len(samples), "tables_per_tiny_group": len(tables)}


def run_bounds(eyes, chart, tables):
    chart_ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    result = {}
    for frame, fixed_prefix in FRAMES.items():
        body_ranks = {
            name: [chart_ranks[glyph] for glyph in row[fixed_prefix:]] for name, row in eyes.items()
        }
        placement, grouped, windows = {}, {}, {}
        for inventory in INVENTORIES:
            placement[inventory] = {
                choice: {name: tables[inventory, choice].placement_bound(row) for name, row in body_ranks.items()}
                for choice in ("ring-sums", "signed-ring-sums")
            }
            grouped[inventory] = {}
            for mode, partition in PARTITIONS.items():
                per_body = {name: split_groups({name: row}, partition) for name, row in body_ranks.items()}
                pooled = split_groups(body_ranks, partition)
                grouped[inventory][mode] = {}
                for choice in OFFSETS:
                    table = tables[inventory, choice]
                    grouped[inventory][mode][choice] = {
                        "bodies": {name: group_bound(groups, table) for name, groups in per_body.items()},
                        "pooled": group_bound(pooled, table),
                    }
            windows[inventory] = window_bounds(body_ranks, tables[inventory, "all-offsets"])
        result[frame] = {"independent_cells": placement, "fixed_groups": grouped, "windows": windows}
    return result


def main():
    start = time.perf_counter()
    protocol = NOTE.read_text(encoding="utf-8").split("### Follow-up 2", 1)[1]
    protocol = protocol.split("\n##", 1)[0].strip().encode()
    tables = {
        (name, choice): Coverage(inventory, offsets)
        for name, inventory in INVENTORIES.items()
        for choice, offsets in OFFSETS.items()
    }
    controls = verify_controls(tables)
    eyes, _, chart, pins = load_inputs()
    bounds = run_bounds(eyes, chart, tables)
    receipt = {
        "command": "python3 -B scripts/work/W079/coverage.py",
        "protocol_sha256": hashlib.sha256(protocol).hexdigest(),
        "script": pin(Path(__file__).resolve(), Path(__file__).read_bytes()),
        "input_pins": pins,
        "controls": controls,
        "inventories": INVENTORIES,
        "offsets": OFFSETS,
        "partitions": PARTITIONS,
        "bounds": bounds,
        "elapsed_seconds": time.perf_counter() - start,
    }
    # Keep compact witnesses without the whitespace overhead from nesting.
    path = RECEIPTS / "coverage.json"
    path.write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print({"controls": controls, "elapsed_seconds": receipt["elapsed_seconds"], "receipt_bytes": path.stat().st_size})


if __name__ == "__main__":
    main()
