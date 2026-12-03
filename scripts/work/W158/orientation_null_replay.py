"""Recompute the orientation null by fixing two charts and screening the third."""

import json
import resource
from collections import Counter
from hashlib import sha256
from itertools import combinations, permutations
from pathlib import Path
from random import Random
from time import process_time

from scripts.work.W158.axis_replay import all_axis_reps
from scripts.work.W158.orientation_replay import actual_codes
from scripts.work.W158.replay import DIGITS, PANELS, RESULTS, independent_eyes, json_read, require


class FixTwo:
    def __init__(self):
        charts = all_axis_reps()
        pairs = list(combinations(range(5), 2))
        self.pair_lookup = {
            5 * a + b: pairs.index(tuple(sorted((a, b))))
            for a in range(5) for b in range(5) if a != b
        }
        self.chart_choices = [tuple(i for i, (a, b) in enumerate(pairs) if (chart[a] - chart[b]) ** 2 == 1)
                              for chart in charts]
        require(all(len(valid) == 4 for valid in self.chart_choices), "Wrong chart edge count")
        self.z_bits = [sum(1 << i for i, valid in enumerate(self.chart_choices) if k in valid)
                       for k in range(len(pairs))]
        self.billboard = (1 << len(charts)) - 1
        self.xy = [tuple(10 * x + y for x in x_valid for y in y_valid)
                   for x_valid in self.chart_choices for y_valid in self.chart_choices]

    def count(self, adjacency):
        required = [0] * 100
        for x_code, y_code, z_code in adjacency:
            x = self.pair_lookup.get(x_code)
            y = self.pair_lookup.get(y_code)
            z = self.pair_lookup.get(z_code)
            if x is not None and y is not None and z is not None:
                required[10 * x + y] |= self.z_bits[z]

        remaining = 0
        for group in self.xy:
            union = 0
            for xy in group:
                union |= required[xy]
                if union == self.billboard:
                    break
            if union != self.billboard:
                remaining += bin(self.billboard ^ union).count("1")
        return 8 * remaining


def regenerate(original, records, rng):
    positions = [[], []]
    for i, record in enumerate(records[25:], start=25):
        positions[int(record["type"] == "down")].append(i)
    for attempt in range(1, 10001):
        trial = list(original)
        for layout in positions:
            order = list(layout)
            rng.shuffle(order)
            trial = [original[order[layout.index(i)]] if i in layout else value
                     for i, value in enumerate(trial)]
        if all(a != b for a, b in zip(trial, trial[1:])):
            return tuple(trial), attempt
    raise TimeoutError("Independent orientation-null draw cap")


def scores(packets, original_records, counter):
    records = [
        [dict(record, digits=DIGITS[label]) for record, label in zip(panel, body)]
        for panel, body in zip(original_records, packets)
    ]
    return [counter.count(actual_codes(records, order)[1]) for order in permutations(range(3))]


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (900, 901))
    start = process_time()
    counter = FixTwo()
    for a, b in combinations(range(5), 2):
        require(counter.count([(5 * b + a, 5 * a + b, 5 * b + a)]) == 8 * (60 ** 3 - 24 ** 3),
                "Independent diagonal control differs")
    eyes = independent_eyes()
    raw = json.loads(Path("data/derived/messages.json").read_text())["messages"]
    physical = [raw[name]["trigrams"][1:] for name in PANELS]
    receipt = json_read("orientation_null.json")
    observed = scores(eyes, physical, counter)
    require(observed == receipt["eye_counts"], "Independent Eye count differs")
    at_or_above = 0
    nonzero = 0
    require(len(receipt["nulls"]) == 199, "Wrong orientation null count")
    for i, row in enumerate(receipt["nulls"]):
        seed = 15807000 + i
        require(seed == row["seed"], "Incorrect orientation null seed")
        rng = Random(seed)
        packets, attempts = zip(*(regenerate(body, panel, rng) for body, panel in zip(eyes, physical)))
        digest = sha256(b"".join(bytes(body) for body in packets)).hexdigest()
        require(list(attempts) == row["attempts"] and digest == row["body_labels_sha256"],
                "Independent orientation null draw differs")
        for a, b, records in zip(eyes, packets, physical):
            require(a[:25] == b[:25], "Orientation null prefix differs")
            require(Counter((cell["type"], value) for cell, value in zip(records, a))
                    == Counter((cell["type"], value) for cell, value in zip(records, b)),
                    "Orientation null strata differ")
        counts = scores(packets, physical, counter)
        require(counts == row["passes_by_down_order"], "Independent chart counts differ")
        at_or_above += sum(counts) >= sum(observed)
        nonzero += any(counts)
        if i % 25 == 24:
            print(f"Replayed {i + 1} orientation-stratified control packets", flush=True)
    require(at_or_above == receipt["nulls_at_or_above_eye"] and nonzero == receipt["nulls_with_survivor"],
            "Independent orientation null tally differs")
    require(receipt["descriptive_upper_tail"] == (1 + at_or_above) / 200,
            "Incorrect orientation null rank")
    result = {
        "nulls_replayed": 199, "orientation_orders_per_packet": 6,
        "nulls_at_or_above_eye": at_or_above, "nulls_with_survivor": nonzero,
        "cpu_seconds": process_time() - start,
    }
    (RESULTS / "orientation_null_replay.json").write_text(json.dumps(result) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
