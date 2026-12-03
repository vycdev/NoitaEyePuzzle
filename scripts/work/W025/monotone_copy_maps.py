"""Score the fixed W025 copy windows and the declared target-rank null."""

import argparse
import csv
import hashlib
import io
import itertools
import json
import platform
import random
import re
import time
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
CSV_PATH = "data/derived/trigrams.csv"
WINDOW_PATH = "notes/COPY_CORES_20261105.md"
PROTOCOL_PATH = "notes/work/WORK_W025.md"
OUTPUT = ROOT / "results/work/W025/monotone_copy_maps.json"
BODY_LENGTHS = dict(zip(
    ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"),
    (98, 102, 117, 101, 136, 123, 118, 119, 113),
))
CONTROL_SEED = 20261203024
NULL_SEED = 20261203025
NULL_DRAWS = 399
WINDOW_ROW = re.compile(
    r"^\|(\d+)\|([EW]\d)\[(\d+):(\d+)\] → ([EW]\d)\[(\d+):(\d+)\]\|",
    re.MULTILINE,
)


@dataclass(frozen=True)
class Window:
    index: int
    source: str
    source_start: int
    source_end: int
    target: str
    target_start: int
    target_end: int

    @property
    def group(self):
        return self.source, self.target, self.target_start - self.source_start


def load_windows(text):
    windows = [
        Window(int(i), source, int(a), int(b), target, int(c), int(d))
        for i, source, a, b, target, c, d in WINDOW_ROW.findall(text)
    ]
    assert [window.index for window in windows] == list(range(18))
    for window in windows:
        width = window.source_end - window.source_start
        assert 25 <= width <= 34
        assert window.target_end - window.target_start == width
    return windows


def load_bodies(raw):
    aliases = {
        ("east" if name.startswith("E") else "west") + name[1:]: name
        for name in BODY_LENGTHS
    }
    framed = {name: [] for name in BODY_LENGTHS}
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8"))):
        values = framed[aliases[row["message"]]]
        digits = row["digits_base5"]
        value = int(row["value"])
        assert len(values) == int(row["index"])
        assert len(digits) == 3 and set(digits) <= set("01234")
        assert value == int(digits, 5)
        values.append(value)
    bodies = {name: values[1:] for name, values in framed.items()}
    assert {name: len(values) for name, values in bodies.items()} == BODY_LENGTHS
    assert all(values[0] == 66 for values in bodies.values())
    assert len({value for values in bodies.values() for value in values}) == 83
    return bodies


def best_chain(weights):
    pairs = sorted(weights)
    if not pairs:
        return 0, []
    totals = [weights[pair] for pair in pairs]
    predecessor = [None] * len(pairs)
    for j, (source, target) in enumerate(pairs):
        for i in range(j):
            left_source, left_target = pairs[i]
            if left_source < source and left_target < target:
                total = totals[i] + weights[pairs[j]]
                if total > totals[j]:
                    totals[j] = total
                    predecessor[j] = i
    end = max(range(len(pairs)), key=totals.__getitem__)
    retained = totals[end]
    chain = []
    while end is not None:
        chain.append(pairs[end])
        end = predecessor[end]
    return retained, chain[::-1]


def comparison(a, b):
    return (a > b) - (a < b)


def order_preserving(aligned):
    return all(
        comparison(a, b) == comparison(x, y)
        for (a, x), (b, y) in itertools.combinations(aligned, 2)
    )


def optimum(aligned):
    retained, chain = best_chain(Counter(aligned))
    keep = set(chain)
    removed = [i for i, pair in enumerate(aligned) if pair not in keep]
    assert len(removed) == len(aligned) - retained
    assert order_preserving([pair for pair in aligned if pair in keep])
    return len(removed), chain, removed


def exhaustive_cost(aligned):
    positions = range(len(aligned))
    for cost in range(len(aligned) + 1):
        for removed in itertools.combinations(positions, cost):
            if order_preserving([pair for i, pair in enumerate(aligned) if i not in removed]):
                return cost
    raise AssertionError("deleting the entire window must succeed")


def bounded_mask_cost(aligned):
    conflicts = [
        (1 << i) | (1 << j)
        for (i, (a, x)), (j, (b, y)) in itertools.combinations(enumerate(aligned), 2)
        if comparison(a, b) != comparison(x, y)
    ]
    masks_checked = 0
    for cost in range(5):
        for removed in itertools.combinations(range(len(aligned)), cost):
            mask = sum(1 << i for i in removed)
            masks_checked += 1
            if all(mask & conflict for conflict in conflicts):
                return cost, masks_checked
    return None, masks_checked


def validate_controls():
    exhaustive_cases = 0
    for width in range(5):
        for aligned in itertools.product(list(itertools.product(range(3), repeat=2)), repeat=width):
            assert optimum(aligned)[0] == exhaustive_cost(aligned)
            exhaustive_cases += 1
    rng = random.Random(CONTROL_SEED)
    for i in range(256):
        width = rng.randrange(5, 11)
        source = rng.choices(range(5), k=width)
        if i % 2:
            permutation = rng.sample(range(5), k=5)
            target = [permutation[label] for label in source]
        else:
            target = rng.choices(range(5), k=width)
        aligned = list(zip(source, target))
        assert optimum(aligned)[0] == exhaustive_cost(aligned)

    for cost in range(6):
        source, target = list(range(10)), list(range(10))
        for i in range(0, 2 * cost, 2):
            target[i], target[i + 1] = target[i + 1], target[i]
        aligned = list(zip(source, target))
        assert optimum(aligned)[0] == exhaustive_cost(aligned) == cost
        assert bounded_mask_cost(aligned)[0] == (cost if cost <= 4 else None)
    repeated = [(0, 1), (0, 1), (1, 0), (1, 0), (2, 2)]
    assert optimum(repeated)[0] == exhaustive_cost(repeated) == bounded_mask_cost(repeated)[0] == 2
    return {"all_short_sequence_pairs": exhaustive_cases, "seeded_pairs": 256, "planted_pairs": 7}


def eye_windows(windows, bodies):
    rows = []
    weights = {}
    groups = {}
    for window in windows:
        source = bodies[window.source][window.source_start:window.source_end]
        target = bodies[window.target][window.target_start:window.target_end]
        assert len(source) == len(target) == window.source_end - window.source_start
        aligned = list(zip(source, target))
        assert len(set(aligned)) == len(set(source)) == len(set(target))
        counts = Counter(aligned)
        cost, chain, removed = optimum(aligned)
        bounded_cost, masks_checked = bounded_mask_cost(aligned)
        assert bounded_cost == (cost if cost <= 4 else None)
        weights[window.index] = counts
        groups.setdefault(window.group, []).append(window.index)
        rows.append({
            "window": window.index,
            "source": [window.source, window.source_start, window.source_end],
            "target": [window.target, window.target_start, window.target_end],
            "width": len(aligned),
            "distinct_pairs": len(counts),
            "cost": cost,
            "retained_chain": [[a, b, counts[a, b]] for a, b in chain],
            "removed_window_offsets": removed,
            "bounded_oracle_masks_checked": masks_checked,
        })
    assert len(groups) == 12
    return rows, weights, groups


def null_draws(weights, members):
    labels = [
        sorted({b for i in group for _, b in weights[i]})
        for group in members
    ]
    rng = random.Random(NULL_SEED)
    draws = []
    for _ in range(NULL_DRAWS):
        minima = []
        for group, ranks in zip(members, labels):
            permuted = ranks.copy()
            rng.shuffle(permuted)
            relabel = dict(zip(ranks, permuted))
            costs = []
            for i in group:
                shuffled = {(a, relabel[b]): count for (a, b), count in weights[i].items()}
                retained, _ = best_chain(shuffled)
                costs.append(sum(shuffled.values()) - retained)
            minima.append(min(costs))
        draws.append(minima)
    return draws


def positive_count(costs):
    return sum(1 <= cost <= 4 for cost in costs)


def run():
    start = time.perf_counter()
    controls = validate_controls()
    controls_seconds = time.perf_counter() - start

    window_bytes = (ROOT / WINDOW_PATH).read_bytes()
    windows = load_windows(window_bytes.decode("utf-8"))
    protocol = (ROOT / PROTOCOL_PATH).read_text(encoding="utf-8")
    fixed_test = protocol.split("## Test as fixed before running\n", 1)[1].split(
        "\n## What was run\n", 1
    )[0]
    raw = (ROOT / CSV_PATH).read_bytes()
    bodies = load_bodies(raw)
    rows, weights, groups = eye_windows(windows, bodies)
    group_rows = [
        {"source": source, "target": target, "displacement": displacement,
         "windows": group, "minimum_cost": min(rows[i]["cost"] for i in group)}
        for (source, target, displacement), group in groups.items()
    ]
    positive = positive_count(row["minimum_cost"] for row in group_rows)
    draws = null_draws(weights, list(groups.values()))
    null_counts = [positive_count(costs) for costs in draws]
    tail_draws = sum(count >= positive for count in null_counts)
    numerator = 1 + tail_draws
    denominator = 1 + NULL_DRAWS
    p = numerator / denominator
    verdict = "NOTHING"
    if positive:
        verdict = "SIGNAL" if positive >= 2 and p <= .05 else "UNCLEAR"

    return {
        "verdict": verdict,
        "python": platform.python_version(),
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "input_sha256": {
            CSV_PATH: hashlib.sha256(raw).hexdigest(),
            WINDOW_PATH: hashlib.sha256(window_bytes).hexdigest(),
            f"{PROTOCOL_PATH} fixed test section": hashlib.sha256(fixed_test.encode()).hexdigest(),
        },
        "controls": {"seed": CONTROL_SEED, **controls},
        "body_lengths": BODY_LENGTHS,
        "windows": rows,
        "groups": group_rows,
        "eye_positive_groups": positive,
        "eye_zero_cost_windows": [row["window"] for row in rows if row["cost"] == 0],
        "eye_zero_cost_groups": [i for i, row in enumerate(group_rows) if row["minimum_cost"] == 0],
        "null": {
            "seed": NULL_SEED,
            "draws": NULL_DRAWS,
            "group_minima_by_draw": draws,
            "positive_group_count_histogram": dict(sorted(Counter(null_counts).items())),
            "zero_cost_group_count_histogram": dict(sorted(
                Counter(costs.count(0) for costs in draws).items()
            )),
            "tail_draws": tail_draws,
            "p_fraction": [numerator, denominator],
            "p": p,
        },
        "runtime_seconds": {"controls": controls_seconds, "total": time.perf_counter() - start},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    result = run()
    with args.output.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")
    print(json.dumps({key: result[key] for key in ("verdict", "eye_positive_groups", "runtime_seconds")}))
