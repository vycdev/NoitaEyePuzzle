"""Frozen two-panel W339 screen on physical pupil orientations."""

import argparse
import hashlib
import itertools
import json
import random
import re
import subprocess
import time
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data/derived/messages.json"
ATLAS_NOTE = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
RESULT = ROOT / "results/work/W339"
GENERATED = ROOT / "generated/work_W339"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
EAST = tuple(name for name in NAMES if name.startswith("E"))
MENU = tuple((right, left) for left, right in itertools.combinations(EAST, 2))
TARGET = ("E5", "E4")
SHIFTS = sorted(range(-6, 7), key=lambda shift: (abs(shift), shift))
WIDTH = 12
SHUFFLE_SEED = 339120501
CONTROL_SEED = 339120502
DRAWS = 399


def now():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def intervals_in_note():
    passages = [line.split("|")[2] for line in ATLAS_NOTE.read_text().splitlines()
                if re.match(r"^\| P\d\d \|", line) and "[" in line.split("|")[2]]
    assert len(passages) == 18
    coverage = {name: set() for name in NAMES}
    for passage in passages:
        endpoints = re.findall(r"([EW]\d) \[(\d+),(\d+)\)", passage)
        assert len(endpoints) == 2
        for name, start, end in endpoints:
            coverage[name].update(range(int(start), int(end)))
    return coverage


def eye_grids():
    document = json.loads(DATA.read_text())["messages"]
    panels = {name: document[f"{'east' if name[0] == 'E' else 'west'}{name[1]}"]
              for name in NAMES}
    coverage = intervals_in_note()
    metadata = {}
    grids = {}
    for name, panel in panels.items():
        grid = [row.copy() for row in panel["rows"]]
        for triangle in panel["trigrams"]:
            if triangle["index"] < 25 or triangle["index"] - 1 in coverage[name]:
                for row, col in triangle["coordinates"]:
                    assert grid[row][col] is not None
                    grid[row][col] = None
        grids[name] = grid
        metadata[name] = {
            "row_lengths": list(map(len, grid)),
            "unmasked_per_row": [sum(pupil is not None for pupil in row) for row in grid],
            "atlas_body_indices": sorted(coverage[name]),
            "masked_pupils": sum(row.count(None) for row in grid),
            "mask_sha256": mask_digest(grid),
        }
    return grids, metadata


def mask_digest(grid):
    return hashlib.sha256(json.dumps([[pupil is not None for pupil in row] for row in grid])
                          .encode()).hexdigest()


def row_mask(row):
    return sum(1 << col for col, pupil in enumerate(row) if pupil is not None)


def common_mask(masks, start):
    return masks[start] & masks[start + 1] & masks[start + 2] & masks[start + 3]


def set_bits(mask):
    while mask:
        first = mask & -mask
        yield first.bit_length() - 1
        mask -= first


def plan(left, right, width=WIDTH):
    """List candidate starts by intersecting real support in all four rows."""
    left_masks = list(map(row_mask, left))
    right_masks = list(map(row_mask, right))
    bands = {}
    for row in range(min(len(left_masks), len(right_masks)) - 3):
        dest = common_mask(right_masks, row)
        zero = common_mask(left_masks, row) & dest
        for shift in SHIFTS:
            distance = abs(shift)
            supported = zero & (dest << distance) & (dest >> distance)
            starts = supported
            for col in range(1, width):
                starts &= supported >> col
            for col in set_bits(starts):
                bands.setdefault((row, col), []).append(shift)
    return dict(sorted(bands.items()))


def separate(first_band, first_shift, second_band, second_shift, width=WIDTH):
    row_a, col_a = first_band
    row_b, col_b = second_band
    if row_b - row_a >= 2:
        return True
    return (abs(col_a - col_b) >= width and
            abs(col_a + first_shift - col_b - second_shift) >= width)


def geometry(bands):
    shift_counts = Counter(shift for shifts in bands.values() for shift in shifts)
    two = 0
    assignments = 0
    nonzero = {band: [shift for shift in shifts if shift] for band, shifts in bands.items()}
    for a, b in itertools.combinations(nonzero, 2):
        count = sum(d != e and separate(a, d, b, e) for d in nonzero[a] for e in nonzero[b])
        two += bool(count)
        assignments += count
    return {
        "bands": len(bands),
        "bands_with_nonzero": sum(bool(shifts) for shifts in nonzero.values()),
        "shifts_per_offset": {shift: shift_counts[shift] for shift in range(-6, 7)},
        "disjoint_band_pairs": two,
        "disjoint_band_shift_assignments": assignments,
    }


def matches(left, right, row, col, shift):
    return sum(a == b for r in (row, row + 1)
               for a, b in zip(left[r][col:col + WIDTH], right[r][col + shift:col + shift + WIDTH]))


def scan(left, right, bands):
    regions = []
    for (row, col), shifts in bands.items():
        train, shift = max(((matches(left, right, row, col, d), d) for d in shifts),
                           key=lambda record: record[0])
        held, zero, reversed_shift = (matches(left, right, row + 2, col, d) for d in (shift, 0, -shift))
        regions.append((row, col, shift, train, held, zero, reversed_shift,
                        min(held - 16, held - zero - 4, held - reversed_shift - 4)))
    nonzero = [region for region in regions if region[2]]
    best_rank = None
    best = None
    eligible_pairs = 0
    calls = 0
    for a, b in itertools.combinations(nonzero, 2):
        if a[2] == b[2] or not separate(a[:2], a[2], b[:2], b[2]):
            continue
        eligible_pairs += 1
        lo, hi = sorted((a[-1], b[-1]))
        calls += lo >= 0
        rank = (lo, hi, a[4] + b[4])
        if best_rank is None or rank > best_rank:
            best_rank, best = rank, (a, b)
    return {"score": best_rank[0] if best_rank is not None else None, "best_two": best,
            "pairs_after_training": eligible_pairs, "qualifying_pairs": calls, "regions": regions}


def shuffle_grid(grid, rng):
    shuffled = []
    for row in grid:
        pupils = [pupil for pupil in row if pupil is not None]
        rng.shuffle(pupils)
        pool = iter(pupils)
        shuffled.append([None if pupil is None else next(pool) for pupil in row])
    return shuffled


def score_value(score):
    return -100 if score is None else score


def eye_experiment():
    started, tick = now(), time.monotonic()
    grids, metadata = eye_grids()
    pairs = {}
    plans = {}
    for pair in MENU:
        left, right = (grids[name] for name in pair)
        bands = plans[pair] = plan(left, right)
        pairs["/".join(pair)] = {"geometry": geometry(bands), "observed": scan(left, right, bands),
                                 "bands": [[*band, shifts] for band, shifts in bands.items()]}
    rng = random.Random(SHUFFLE_SEED)
    nulls = []
    for _ in range(DRAWS):
        shuffled = {name: shuffle_grid(grids[name], rng) for name in EAST}
        nulls.append([scan(shuffled[a], shuffled[b], plans[a, b])["score"] for a, b in MENU])
    maxima = [max(row, key=score_value) for row in nulls]
    for result in pairs.values():
        actual = score_value(result["observed"]["score"])
        exceed = sum(score_value(maximum) >= actual for maximum in maxima)
        result.update({"null_menu_exceedances": exceed, "tail": (exceed + 1) / (DRAWS + 1)})
    write(RESULT / "eye.json", {
        "start_utc": started, "end_utc": now(), "seconds": time.monotonic() - tick,
        "target": "/".join(TARGET), "panel_metadata": metadata, "pair_menu": MENU,
        "region_fields": ["training_row", "column", "shift", "training", "held", "zero", "reversed", "margin"],
        "pairs": pairs, "seed": SHUFFLE_SEED, "null_pair_scores": nulls, "null_maxima": maxima,
    })


def carrier(rng, edges):
    left, right = [], []
    for row in range(16):
        left.append([None] * (42 - row % 3))
        right.append([None] * (42 - (row + 1) % 3))
    zones = (2, 9)
    for row_start, edge in zip(zones, edges):
        for row in range(row_start, row_start + 4):
            for col in range(edge - 2, edge + 14):
                left[row][col] = rng.randrange(5)
            for col in range(edge - 8, edge + 20):
                right[row][col] = rng.randrange(5)
    return left, right


def paste(left, right, truths):
    twin = [row.copy() for row in right]
    for row_start, edge, shift in truths:
        for row in range(row_start, row_start + 4):
            for col in range(edge, edge + WIDTH):
                twin[row][col + shift] = left[row][col]
    return twin


def globally_shifted(left, right, shift):
    twin = [row.copy() for row in right]
    for row, line in enumerate(left):
        for col, pupil in enumerate(line):
            if pupil is not None and twin[row][col + shift] is not None:
                twin[row][col + shift] = pupil
    return twin


def controls():
    started, tick = now(), time.monotonic()
    rng = random.Random(CONTROL_SEED)
    cohort, packets = [], []
    nonzero_shifts = [shift for shift in SHIFTS if shift]
    for case in range(24):
        edges = rng.sample(range(11, 18), 2)
        shifts = rng.sample(nonzero_shifts, 2)
        truths = list(zip((2, 9), edges, shifts))
        left, right = carrier(rng, edges)
        stereo = paste(left, right, truths)
        dose = 2 * (case % 4)
        for row, col, shift in truths:
            for position in rng.sample(range(24), dose):
                r, c = row + 2 + position // WIDTH, col + shift + position % WIDTH
                stereo[r][c] = (stereo[r][c] + rng.randrange(1, 5)) % 5
        alternatives = {
            "two_disparity": stereo, "single_image": globally_shifted(left, right, 0),
            "shuffled": shuffle_grid(stereo, rng),
            "constant_nonzero": globally_shifted(left, right, shifts[0]),
        }
        bands = plan(left, right)
        evaluations = {arm: scan(left, twin, bands) for arm, twin in alternatives.items()}
        two = evaluations["two_disparity"]
        recovered = two["qualifying_pairs"] > 0 and all(
            region[0] == row and region[2] == shift and abs(region[1] - col) <= 3
            for region, (row, col, shift) in zip(two["best_two"], truths))
        cohort.append({"case": case, "truth": truths, "holdout_substitutions_per_zone": dose,
                       "recovered": recovered,
                       "arms": {arm: {k: v for k, v in data.items() if k != "regions"}
                                for arm, data in evaluations.items()}})
        packets.append({"case": case, "truth": truths, "left": left, "alternatives": alternatives})
    summaries = {arm: sum(row["arms"][arm]["qualifying_pairs"] > 0 for row in cohort)
                 for arm in alternatives}
    truth_count = sum(row["recovered"] for row in cohort)
    write(GENERATED / "control_packets.json", packets)
    write(RESULT / "controls.json", {
        "start_utc": started, "end_utc": now(), "seconds": time.monotonic() - tick,
        "seed": CONTROL_SEED, "true_recoveries": truth_count, "calls": summaries,
        "qualified": truth_count >= 18 and all(count <= 2 for arm, count in summaries.items()
                                               if arm != "two_disparity"),
        "cases": cohort,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    args = parser.parse_args()
    (controls if args.stage == "controls" else eye_experiment)()
