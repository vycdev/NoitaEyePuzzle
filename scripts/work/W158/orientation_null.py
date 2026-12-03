"""Measure exact adjacent-only compatibility over the full orientation menu."""

import json
import resource
from collections import Counter
from hashlib import sha256
from itertools import combinations
from random import Random
from time import process_time

from scripts.work.W158.axis_menu import ALL, LAYOUTS, count_bits, diagonal_tables, within_printed_rows
from scripts.work.W158.orientation import ORDERS, apply_order, source_indices
from scripts.work.W158.pam5 import OUTPUT, no_doubles, read_csv, require, write_json


PREFIX = 25
SEEDS = range(15807000, 15807199)


class LayoutCounter:
    def __init__(self):
        blocks = diagonal_tables()
        self.tables = [tuple(blocks[axis][c] for axis, c in enumerate(choice)) for choice in LAYOUTS]

    def count(self, codes):
        pairs = tuple(dict.fromkeys((x, y, z) for x, y, z in codes
                                    if all(v // 5 != v % 5 for v in (x, y, z))))
        survivors = 0
        for first, second, third in self.tables:
            forbidden = 0
            for x, y, z in pairs:
                forbidden |= first[x] & second[y] & third[z]
                if forbidden == ALL:
                    break
            if forbidden != ALL:
                survivors += count_bits(ALL ^ forbidden)
        return 8 * survivors


def shuffled_body(body, flags, rng):
    locations = [[i for i in range(PREFIX, len(body)) if flags[i] == flag]
                 for flag in (False, True)]
    for attempt in range(1, 10001):
        candidate = list(body)
        for indices in locations:
            labels = [body[i] for i in indices]
            rng.shuffle(labels)
            for i, label in zip(indices, labels):
                candidate[i] = label
        if no_doubles(candidate):
            return tuple(candidate), attempt
    raise TimeoutError("Orientation-stratified shuffle exhausted its rejection allowance")


def check_structure(body, flags, candidate):
    require(candidate[:PREFIX] == body[:PREFIX] and len(candidate) == len(body),
            "Orientation-null prefix or length changed")
    require(no_doubles(candidate), "Orientation-null double")
    for flag in (False, True):
        require(Counter(label for label, down in zip(body, flags) if down == flag)
                == Counter(label for label, down in zip(candidate, flags) if down == flag),
                "Orientation-null tagged histogram changed")


def score(bodies, paths, flags, counter):
    counts = []
    for order in ORDERS:
        corrected = apply_order(bodies, flags, order)
        pairs = within_printed_rows(corrected, paths)
        counts.append(counter.count(code for panel in pairs for code in panel))
    return counts


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (900, 901))
    start = process_time()
    counter = LayoutCounter()
    for a, b in combinations(range(5), 2):
        require(counter.count([(5 * a + b,) * 3]) == 8 * (60 ** 3 - 24 ** 3),
                "Single-diagonal control fails")

    eyes = read_csv()
    paths, flags = source_indices(eyes)
    observed = score(eyes, paths, flags, counter)
    baseline = json.loads((OUTPUT / "orientation.json").read_text())["results"]
    require(observed == [row["full_chart_passes"][0] for row in baseline], "Eye menu count changed")
    rows = []
    for seed in SEEDS:
        rng = Random(seed)
        packets, attempts = zip(*(shuffled_body(body, down, rng) for body, down in zip(eyes, flags)))
        for body, down, packet in zip(eyes, flags, packets):
            check_structure(body, down, packet)
        matched = score(packets, paths, flags, counter)
        rows.append({
            "seed": seed, "attempts": attempts, "passes_by_down_order": matched,
            "body_labels_sha256": sha256(bytes(label for body in packets for label in body)).hexdigest(),
        })
        if len(rows) % 25 == 0:
            print(f"Scored {len(rows)} orientation-stratified control packets", flush=True)
    total = sum(observed)
    sums = [sum(row["passes_by_down_order"]) for row in rows]
    advanced = sum(count >= total for count in sums)
    any_survivors = sum(bool(count) for count in sums)
    write_json("orientation_null.json", {
        "settings_per_packet": len(ORDERS) * 120 ** 3, "eye_counts": observed,
        "nulls": rows, "nulls_with_survivor": any_survivors, "nulls_at_or_above_eye": advanced,
        "descriptive_upper_tail": (1 + advanced) / 200, "cpu_seconds": process_time() - start,
    })
    print(f"Eye {total}, nulls with survivors {any_survivors}/199, nulls at or above Eye {advanced}/199")


if __name__ == "__main__":
    main()
