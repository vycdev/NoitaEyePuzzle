"""Independent CSV framing, pair projection, and integer certificate replay."""
from argparse import ArgumentParser
from collections import Counter
import csv
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W213"
CSV = ROOT / "data/derived/trigrams.csv"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")


def csv_bodies():
    rows = {name: [] for name in NAMES}
    with CSV.open(encoding="utf-8", newline="") as handle:
        for record in csv.DictReader(handle):
            row = rows[record["message"]]
            digits = record["digits_base5"]
            assert len(digits) == 3 and all(c in "01234" for c in digits)
            value = int(digits, 5)
            assert value == int(record["value"]) and len(row) == int(record["index"])
            row.append(value)
    assert all(len(row) > 1 and row[1] == 66 for row in rows.values())
    return tuple(tuple(rows[name][1:]) for name in NAMES)


def projection_levels(bodies, n):
    positions = [[[] for _ in range(n)] for _ in bodies]
    for index, body in enumerate(bodies):
        for offset, label in enumerate(body):
            positions[index][label].append(offset)
    levels = [[0] * n for _ in range(n)]
    for a, b in combinations(range(n), 2):
        peak = 0
        for sites in positions:
            events = sorted([(i, 1) for i in sites[a]] + [(i, -1) for i in sites[b]])
            balance = 0
            for _, delta in events:
                balance += delta
                peak = max(peak, abs(balance))
        levels[a][b] = levels[b][a] = peak
    return levels


def replay_partition(bodies, partition, n, classes, size_cap):
    assert len(partition) == classes
    assert all(1 <= len(group) <= size_cap for group in partition)
    assert sorted(label for group in partition for label in group) == list(range(n))
    owners = {label: i for i, group in enumerate(partition) for label in group}
    maxima = [0] * classes
    for body in bodies:
        counters = [dict.fromkeys(group, 0) for group in partition]
        for label in body:
            owner = owners[label]
            counters[owner][label] += 1
            for index, counts in enumerate(counters):
                values = counts.values()
                maxima[index] = max(maxima[index], max(values) - min(values))
    return maxima


def verify_resource(levels, scope, witness, size_cap):
    labels = witness["labels"]
    r = witness["capacity"]
    assert len(set(labels)) == len(labels) and set(labels) <= set(scope)
    assert all(levels[a][b] > 1 for a, b in combinations(labels, 2))
    assert 1 <= r <= size_cap and r <= len(labels)
    assert any(all(levels[a][b] <= 2 for a, b in combinations(s, 2))
               for s in combinations(labels, r))
    if r < size_cap:
        assert all(any(levels[a][b] > 2 for a, b in combinations(s, 2))
                   for s in combinations(labels, r + 1))


def verify_bounds(levels, bounds, size_cap):
    n = len(levels)
    ceiling = len(bounds["class_floors"]) - 1
    verify_resource(levels, range(n), bounds["whole"], size_cap)
    components = bounds["components"]
    assert sorted(a for component in components for a in component["labels"]) == list(range(n))
    floors = []
    for component in components:
        scope = set(component["labels"])
        assert all(levels[a][b] > 2 for a in scope for b in set(range(n)) - scope)
        first = min(scope)
        seen = {first}
        waiting = [first]
        while waiting:
            a = waiting.pop()
            for b in scope - seen:
                if levels[a][b] <= 2:
                    seen.add(b)
                    waiting.append(b)
        assert seen == scope
        bound = 1
        while bound * size_cap < len(scope):
            bound += 1
        if any(levels[a][b] > 2 for a, b in combinations(scope, 2)):
            bound = max(bound, 2)
        assert bound == component["size_or_split_floor"]
        witness = component["witness"]
        verify_resource(levels, scope, witness, size_cap)
        floors.append((bound, len(witness["labels"]), witness["capacity"] - 1))
    # Enumerate reachable (exceptions used, class floor), keeping every state.
    possible = {(0, 0)}
    for base, m, saving in floors:
        possible = {(used + e, value + max(base, m - e * saving))
                    for used, value in possible for e in range(ceiling + 1 - used)}
    whole = bounds["whole"]
    checked = [max(min(value for used, value in possible if used <= e),
                   len(whole["labels"]) - e * (whole["capacity"] - 1))
               for e in range(ceiling + 1)]
    assert checked == bounds["class_floors"]
    return checked


def shuffle_again(bodies, seed, cutoff=0, bins=1):
    rng = random.Random(seed)
    shuffled, counts = [], []
    for body in bodies:
        width = len(body) - cutoff
        boundaries = [cutoff + width * i // bins for i in range(bins + 1)]
        for tries in range(1, 10_001):
            sample = list(body)
            for a, b in zip(boundaries, boundaries[1:]):
                part = sample[a:b]
                for i in range(len(part) - 1, 0, -1):
                    j = rng.randrange(i + 1)
                    part[i], part[j] = part[j], part[i]
                sample[a:b] = part
            if len(sample) == 1 or all(sample[i - 1] != sample[i] for i in range(1, len(sample))):
                assert tuple(sample[:cutoff]) == body[:cutoff]
                assert all(Counter(sample[a:b]) == Counter(body[a:b])
                           for a, b in zip(boundaries, boundaries[1:]))
                shuffled.append(tuple(sample))
                counts.append(tries)
                break
        else:
            raise TimeoutError("shuffle attempt cap")
    return tuple(shuffled), counts


def verify_packet(bodies, row):
    signature = hashlib.sha256(b"\xff".join(map(bytes, bodies))).hexdigest()
    assert signature == row["body_signature"]
    n, size_cap = row["label_count"], row["size_cap"]
    levels = projection_levels(bodies, n)
    counts = Counter(levels[a][b] for a, b in combinations(range(n), 2))
    assert {str(k): v for k, v in counts.items()} == row["pair_level_counts"]
    assert sum(counts[i] for i in (0, 1)) == row["strict_edges"]
    assert sum(counts[i] for i in (0, 1, 2)) == row["relaxed_edges"]
    floors = verify_bounds(levels, row["bounds"], size_cap)
    grades = {}
    for key, decision in row["decisions"].items():
        ceiling = int(key)
        certified_negative = floors[ceiling] > row["class_count"]
        assert decision["bound_refutes"] == certified_negative
        if decision["partition"]:
            maxima = replay_partition(bodies, decision["partition"], n, row["class_count"], size_cap)
            assert max(maxima) <= 2 and maxima.count(2) <= ceiling
            assert {str(k): v for k, v in Counter(maxima).items()} == decision["partition_maxima_counts"]
            grades[key] = "SAT"
        elif certified_negative:
            grades[key] = "UNSAT_BOUND"
        else:
            grades[key] = "UNKNOWN"
    return grades, levels


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    start = time.process_time()
    manifest = json.loads((OUT / "panel.json").read_text())
    for name, digest in manifest["input_hashes"].items():
        assert name in {"data/derived/messages.json", "data/derived/trigrams.csv"}
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    eyes = csv_bodies()
    assert tuple(map(len, eyes)) == tuple(manifest["lengths"])
    grades = {}
    for name in manifest["packets"]:
        row = json.loads((OUT / name).read_text())
        if row["seed"] is None:
            bodies = eyes
        else:
            bodies, attempts = shuffle_again(eyes, row["seed"])
            assert attempts == row["shuffle_attempts"]
        grades[name], levels = verify_packet(bodies, row)
    received = {"utc": args.utc, "packet_grades": grades, "prefix_pair_graphs_checked": len(grades),
                "pairs_per_graph": 3403, "cpu_seconds": time.process_time() - start}
    with (OUT / "audit.json").open("x", encoding="utf-8") as handle:
        json.dump(received, handle, sort_keys=True, indent=2)
        handle.write("\n")
    print(received)


if __name__ == "__main__":
    main()
