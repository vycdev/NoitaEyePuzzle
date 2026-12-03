#!/usr/bin/env python3
"""Run the frozen W074 atlas-neighbor screen using weighted assignment."""

import csv
import hashlib
import json
import random
import re
import time
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
CSV = ROOT / "data/derived/trigrams.csv"
OUT = ROOT / "results/work/W074"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
DELTAS = (-2, -1, 1, 2)
PREFIX = 24
TRIALS = 399
SEED = 74012026


def has_double(values):
    return any(first == second for first, second in zip(values, values[1:]))


def writing_digest(value):
    payload = json.dumps(value, separators=(",", ":"), sort_keys=True).encode()
    return hashlib.sha256(payload).hexdigest()


def read_atlas():
    rows = []
    pattern = (r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / "
               r"([EW]\d) \[(\d+),(\d+)\) \|")
    for row in re.finditer(pattern, ATLAS.read_text(), re.MULTILINE):
        id_, source, lo, hi, target, target_lo, target_hi = row.groups()
        start, end = int(lo), int(hi)
        target_start, target_end = int(target_lo), int(target_hi)
        width = end - start
        assert width == target_end - target_start and 25 <= width <= 34
        assert NAMES.index(source) < NAMES.index(target)
        rows.append((id_, source, start, target, target_start, width))
    assert [row[0] for row in rows] == [f"P{i:02}" for i in range(1, 19)]
    return rows


def read_ciphertext():
    long_names = {
        f"{'east' if name[0] == 'E' else 'west'}{name[1]}": name
        for name in NAMES
    }
    full = {name: [] for name in NAMES}
    with CSV.open(newline="") as stream:
        for cell in csv.DictReader(stream):
            seq = full[long_names[cell["message"]]]
            index, value = int(cell["index"]), int(cell["value"])
            assert index == len(seq) and 0 <= value < 83
            assert int(cell["digits_base5"], 5) == value
            seq.append(value)
    bodies = {name: tuple(seq[1:]) for name, seq in full.items()}
    assert sum(map(len, bodies.values())) == 1027
    for name in NAMES:
        assert bodies[name][0] == 66 and not has_double(bodies[name])
    return full, bodies


def assignment(weights):
    """Square maximum-weight assignment, certified by integer dual potentials."""
    size = len(weights)
    ceiling = max(max(row) for row in weights)
    costs = [[ceiling - weight for weight in row] for row in weights]
    row_potential = [0] * (size + 1)
    col_potential = [0] * (size + 1)
    row_at = [0] * (size + 1)
    previous_col = [0] * (size + 1)

    for row in range(1, size + 1):
        row_at[0] = row
        col = 0
        unused_slack = [float("inf")] * (size + 1)
        explored = [False] * (size + 1)
        while True:
            explored[col] = True
            active_row = row_at[col]
            row_costs = costs[active_row - 1]
            delta = float("inf")
            for other in range(1, size + 1):
                if explored[other]:
                    continue
                reduced = row_costs[other - 1] - row_potential[active_row] - col_potential[other]
                if reduced < unused_slack[other]:
                    unused_slack[other] = reduced
                    previous_col[other] = col
                if unused_slack[other] < delta:
                    delta = unused_slack[other]
                    next_col = other
            for other in range(size + 1):
                if explored[other]:
                    row_potential[row_at[other]] += delta
                    col_potential[other] -= delta
                else:
                    unused_slack[other] -= delta
            col = next_col
            if row_at[col] == 0:
                break

        while col:
            earlier = previous_col[col]
            row_at[col] = row_at[earlier]
            col = earlier

    pairs = [(row - 1, col - 1) for col, row in enumerate(row_at[1:], 1)]
    assert sorted(row for row, _ in pairs) == list(range(size))
    for row, row_costs in enumerate(costs, 1):
        assert all(cost >= row_potential[row] + col_potential[col]
                   for col, cost in enumerate(row_costs, 1))
    assert all(costs[row][col] == row_potential[row + 1] + col_potential[col + 1]
               for row, col in pairs)
    return pairs


def matching(left, right):
    assert len(left) == len(right)
    if not left:
        return []
    counts = Counter(zip(left, right))
    sources, targets = sorted(set(left)), sorted(set(right))
    size = max(len(sources), len(targets))
    weights = [
        [counts[sources[row], targets[col]] if row < len(sources) and col < len(targets) else 0
         for col in range(size)]
        for row in range(size)
    ]
    arrows = sorted((sources[row], targets[col]) for row, col in assignment(weights)
                    if weights[row][col])
    return arrows


def greedy_witness(left, right):
    used = set()
    witness = []
    for first, second in combinations(range(len(left)), 2):
        conflict = (left[first] == left[second]) != (right[first] == right[second])
        if conflict and first not in used and second not in used:
            used.update((first, second))
            witness.append((first, second))
    return witness


def repeating(values):
    return sum(count >= 2 for count in Counter(values).values())


def optimal_deletions(left, right):
    arrows = matching(left, right)
    forward = dict(arrows)
    assert len(forward) == len(arrows) == len(set(forward.values()))
    deletions = [i for i, (x, y) in enumerate(zip(left, right)) if forward.get(x) != y]
    return deletions, arrows


def assess(left, right):
    repeats = [repeating(left), repeating(right)]
    if min(repeats) < 2:
        return ("low_repeats", None, None, repeats), {}
    deletions, arrows = optimal_deletions(left, right)
    witness = greedy_witness(left, right)
    cost = len(deletions)
    assert len(witness) <= cost
    assert all(first in deletions or second in deletions for first, second in witness)
    detail = {"witness": witness, "deletions": deletions, "retained_map": arrows}
    return ("eligible" if cost else "exact", cost, len(witness), repeats), detail


def double_free_rotations(body):
    suffix = body[PREFIX:]
    valid = {}
    for shift in range(len(suffix)):
        candidate = body[:PREFIX] + suffix[shift:] + suffix[:shift]
        if not has_double(candidate):
            valid[shift] = candidate
    assert 0 in valid
    return valid


def evaluate(bodies, atlas, keep_rows=False):
    dispositions = Counter()
    costs = Counter()
    lower_bounds = Counter()
    hit_pairs = set()
    stream = []
    records = []
    for id_, source, start, target, target_start, width in atlas:
        left = bodies[source][start:start + width]
        assert len(left) == width
        for shift in DELTAS:
            target_index = target_start + shift
            if target_index < 0 or target_index + width > len(bodies[target]):
                row = ("out_of_body", None, None, None)
                detail = {}
            else:
                right = bodies[target][target_index:target_index + width]
                row, detail = assess(left, right)
            status, cost, lower, repeats = row
            stream.append((id_, shift, *row))
            dispositions[status] += 1
            if status == "eligible":
                costs[cost] += 1
                lower_bounds[lower] += 1
                if cost == 1:
                    hit_pairs.add((source, target))
            if keep_rows:
                records.append({
                    "id": id_,
                    "source": [source, start, start + width],
                    "target": [target, target_index, target_index + width],
                    "delta": shift,
                    "status": status,
                    "cost": cost,
                    "greedy_bound": lower,
                    "repeating_labels": repeats,
                    **detail,
                })
    result = {
        "dispositions": dispositions,
        "costs": costs,
        "greedy_bounds": lower_bounds,
        "hits": costs[1],
        "hit_pairs": sorted(hit_pairs),
        "rows_sha256": writing_digest(stream),
    }
    if keep_rows:
        result["rows"] = records
    return result


def fraction(report):
    return Fraction(report["hits"], report["dispositions"].get("eligible", 0) or 1)


def main():
    started = time.perf_counter()
    atlas = read_atlas()
    full, bodies = read_ciphertext()
    for _, source, start, target, target_start, width in atlas:
        left = bodies[source][start:start + width]
        right = bodies[target][target_start:target_start + width]
        assert len(left) == width and not optimal_deletions(left, right)[0]
    legal = {name: double_free_rotations(bodies[name]) for name in NAMES}
    rng = random.Random(SEED)
    eye = evaluate(bodies, atlas, keep_rows=True)
    nulls = []
    for _ in range(TRIALS):
        offsets = [rng.choice(tuple(legal[name])) for name in NAMES]
        rotated = {name: legal[name][offset] for name, offset in zip(NAMES, offsets)}
        nulls.append({"offsets": offsets, **evaluate(rotated, atlas)})
    exceed = sum(fraction(row) >= fraction(eye) for row in nulls)
    tail = Fraction(exceed + 1, TRIALS + 1)
    verdict = "NOTHING"
    if eye["hits"]:
        verdict = "SIGNAL" if len(eye["hit_pairs"]) >= 2 and tail <= Fraction(1, 20) else "UNCLEAR"

    receipt = {
        "menu": len(atlas) * len(DELTAS),
        "atlas_cores_exact": len(atlas),
        "body_order": NAMES,
        "body_lengths": {name: len(bodies[name]) for name in NAMES},
        "framed_sequences_sha256": writing_digest(full),
        "csv_sha256": hashlib.sha256(CSV.read_bytes()).hexdigest(),
        "atlas_sha256": hashlib.sha256(ATLAS.read_bytes()).hexdigest(),
        "seed": SEED,
        "admissible_offsets": {name: len(options) for name, options in legal.items()},
        "eye": eye,
        "nulls": nulls,
        "null_exceedances": exceed,
        "inclusive_p": str(tail),
        "verdict": verdict,
        "wall_seconds": round(time.perf_counter() - started, 6),
    }
    (OUT / "primary.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: receipt[key] for key in ("menu", "null_exceedances", "inclusive_p", "verdict", "wall_seconds")}))
    print(json.dumps({key: value for key, value in eye.items() if key != "rows"}, sort_keys=True))


if __name__ == "__main__":
    main()
