"""Test the fixed-chart forward-riffle bounds on four registered Eye arrows."""

import csv
import hashlib
import itertools
import json
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, load

CSV_PATH = ROOT / "data/derived/trigrams.csv"
JSON_PATH = ROOT / "data/derived/messages.json"
BODY_NAMES = dict(zip(("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"), NAMES))
WINDOWS = (
    ("P01", "E1", 52, "E2", 64, 25, 22),
    ("P03", "W1", 28, "E2", 33, 28, 21),
    ("P09", "E4", 67, "W4", 70, 34, 27),
    ("P18", "W4", 33, "E5", 32, 33, 27),
)
SIZE = 83
CAPS = (2, 4, 8)
PLANT_SEED, PLANTS_PER_DEPTH = 46001, 32
NULL_SEED, NULL_DRAWS = 46002, 4096


def load_csv_values():
    indexed = {name: {} for name in NAMES}
    with CSV_PATH.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            message = indexed[row["message"]]
            index = int(row["index"])
            value = int(row["value"])
            assert index not in message and value == int(row["digits_base5"], 5)
            message[index] = value
    return {name: [message[index] for index in range(len(message))]
            for name, message in indexed.items()}


def display_inverse(display):
    inverse = [0] * len(display)
    for new_slot, old_card in enumerate(display):
        inverse[old_card] = new_slot
    return inverse


def run_count(values):
    return 1 + sum(left > right for left, right in zip(values, values[1:]))


def report_pair(chart, old_rank, new_rank, coordinates):
    return {
        "old_rank": old_rank,
        "new_rank": new_rank,
        "right_glyph": chart[old_rank],
        "left_glyph": chart[new_rank],
        "body_positions_left_right": coordinates,
    }


def measure_window(window, values, replay_values, chart):
    name, left, left_start, right, right_start, length, distinct = window
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    left_values = values[BODY_NAMES[left]][1:]
    right_values = values[BODY_NAMES[right]][1:]
    left_slice = left_values[left_start:left_start + length]
    right_slice = right_values[right_start:right_start + length]
    assert len(left_slice) == len(right_slice) == length

    forward, inverse, coordinates = {}, {}, {}
    for offset, (left_glyph, right_glyph) in enumerate(zip(left_slice, right_slice)):
        new, old = ranks[left_glyph], ranks[right_glyph]
        if forward.setdefault(new, old) != old or inverse.setdefault(old, new) != new:
            raise ValueError(f"{name} does not define a partial bijection at offset {offset}")
        coordinates.setdefault(old, []).append([left_start + offset, right_start + offset])
    assert len(inverse) == len(forward) == distinct
    pairs = [report_pair(chart, old, inverse[old], coordinates[old]) for old in sorted(inverse)]
    descents = [[before, after] for before, after in zip(pairs, pairs[1:])
                if before["new_rank"] > after["new_rank"]]

    # Replay by grouping each right glyph's actual positions, without using the
    # canonical-map builder or its representation of observed inverse ranks.
    left_replay = replay_values[BODY_NAMES[left]][1:][left_start:left_start + length]
    right_replay = replay_values[BODY_NAMES[right]][1:][right_start:right_start + length]
    replay_pairs = []
    replay_targets = []
    for old_rank, glyph in enumerate(chart):
        offsets = [i for i, value in enumerate(right_replay) if value == glyph]
        if offsets:
            left_glyphs = {left_replay[i] for i in offsets}
            assert len(left_glyphs) == 1
            left_glyph = left_glyphs.pop()
            replay_targets.append(left_glyph)
            replay_pairs.append(report_pair(chart, old_rank, chart.index(left_glyph),
                                            [[left_start + i, right_start + i] for i in offsets]))
    replay_descents = [[replay_pairs[i - 1], replay_pairs[i]] for i in range(1, distinct)
                       if replay_targets[i] < replay_targets[i - 1]]
    assert len(set(replay_targets)) == distinct
    assert pairs == replay_pairs and descents == replay_descents
    return {
        "window": name,
        "left": [left, left_start, left_start + length],
        "right": [right, right_start, right_start + length],
        "aligned_pairs": length,
        "inverse_pairs_sorted_by_domain": pairs,
        "descents": descents,
        "runs": 1 + len(descents),
        "survives_depths": [k for k, cap in enumerate(CAPS, 1) if len(descents) < cap],
    }


def riffle(display, rng):
    cut = sum(rng.getrandbits(1) for _ in display)
    left, right = 0, cut
    shuffled, drops = [], []
    for remaining in range(len(display), 0, -1):
        take_right = rng.randrange(remaining) >= cut - left
        drops.append(take_right)
        if take_right:
            shuffled.append(display[right])
            right += 1
        else:
            shuffled.append(display[left])
            left += 1
    return shuffled, (cut, drops)


def replay_cuts(size, trace):
    positions = list(range(size))
    for cut, drops in trace:
        # Concatenate the destination slots of each packet in old-slot order.
        left_slots = [i for i, take_right in enumerate(drops) if not take_right]
        right_slots = [i for i, take_right in enumerate(drops) if take_right]
        assert len(left_slots) == cut and len(right_slots) == size - cut
        old_to_new = left_slots + right_slots
        positions = [old_to_new[slot] for slot in positions]
    return positions


def hand_control():
    display = [0, 4, 1, 5, 2, 6, 3, 7]
    inverse = display_inverse(display)
    mask = [1, 2, 4, 6]
    partial = [inverse[i] for i in mask]
    assert inverse == replay_cuts(8, [(4, [False, True] * 4)])
    assert inverse == [0, 2, 4, 6, 1, 3, 5, 7]
    assert [run_count(order) for order in (display, inverse, partial)] == [4, 2, 2]
    assert partial == [2, 4, 1, 5]
    return {"display": display, "inverse": inverse, "mask": mask, "partial_inverse": partial,
            "display_runs": 4, "inverse_runs": 2, "partial_runs": 2, "descent_domain": [2, 4]}


def check_plants(masks):
    rng = random.Random(PLANT_SEED)
    by_depth = {}
    for depth, cap in enumerate(CAPS, 1):
        histograms = {name: Counter() for name in masks}
        for _ in range(PLANTS_PER_DEPTH):
            display, trace = list(range(SIZE)), []
            for _ in range(depth):
                display, step = riffle(display, rng)
                trace.append(step)
            inverse = display_inverse(display)
            replay = replay_cuts(SIZE, trace)
            assert sorted(display) == list(range(SIZE)) and inverse == replay
            for name, mask in masks.items():
                runs = run_count([inverse[rank] for rank in mask])
                replay_runs = 1 + sum(replay[rank] < replay[mask[i - 1]]
                                      for i, rank in enumerate(mask) if i > 0)
                assert runs == replay_runs and runs <= cap
                histograms[name][runs] += 1
        by_depth[depth] = histograms
    return by_depth


def eulerian_counts(size):
    counts = [1]
    for n in range(2, size + 1):
        padded = [0] + counts + [0]
        counts = [(d + 1) * padded[d + 1] + (n - d) * padded[d] for d in range(n)]
    return counts


def check_eulerian_counts():
    checked = 0
    for n in range(1, 8):
        exhaustive = Counter(run_count(p) for p in itertools.permutations(range(n)))
        assert [exhaustive[r] for r in range(1, n + 1)] == eulerian_counts(n)
        checked += sum(exhaustive.values())
    return checked


def compare_null(observed, mask, rng):
    hist = Counter()
    for _ in range(NULL_DRAWS):
        inverse = list(range(SIZE))
        rng.shuffle(inverse)
        hist[run_count([inverse[i] for i in mask])] += 1

    counts = eulerian_counts(len(mask))
    denominator = math.factorial(len(mask))
    assert sum(counts) == denominator
    numerator = sum(counts[:observed])
    return {
        "draws": NULL_DRAWS,
        "run_histogram": dict(sorted(hist.items())),
        "simulated_mean_runs": sum(r * n for r, n in hist.items()) / NULL_DRAWS,
        "exact_mean_runs": (len(mask) + 1) / 2,
        "draws_at_or_below_caps": [sum(n for r, n in hist.items() if r <= cap) for cap in CAPS],
        "exact_probabilities_at_or_below_caps": [sum(counts[:cap]) / denominator for cap in CAPS],
        "draws_at_or_below_eye": sum(n for r, n in hist.items() if r <= observed),
        "exact_lower_tail_counts": [numerator, denominator],
        "exact_lower_tail": numerator / denominator,
        "bonferroni_lower_tail": min(1.0, len(WINDOWS) * numerator / denominator),
    }


def main():
    started = time.perf_counter()
    hand = hand_control()
    exhaustive = check_eulerian_counts()
    values = load_csv_values()
    replay_values = {name: record["values"] for name, record in load().items()}
    assert values == replay_values and all(message[1] == 66 for message in values.values())
    chart = sorted({glyph for message in values.values() for glyph in message})
    assert len(chart) == SIZE

    windows = [measure_window(window, values, replay_values, chart) for window in WINDOWS]
    masks = {window["window"]: [pair["old_rank"] for pair in window["inverse_pairs_sorted_by_domain"]]
             for window in windows}
    plants = check_plants({"full": list(range(SIZE)), **masks})
    rng = random.Random(NULL_SEED)
    for window in windows:
        window["unrestricted_null"] = compare_null(window["runs"], masks[window["window"]], rng)
    survivors = [w for w in windows if w["survives_depths"]]
    if any(w["unrestricted_null"]["bonferroni_lower_tail"] <= 0.05 for w in survivors):
        verdict = "SIGNAL"
    else:
        verdict = "UNCLEAR" if survivors else "NOTHING"

    result = {
        "input_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                         for path in (CSV_PATH, JSON_PATH)},
        "python": sys.version.split()[0],
        "chart": chart,
        "caps": CAPS,
        "replayed_corpus_cells": sum(map(len, values.values())),
        "hand_control": hand,
        "plant_seed": PLANT_SEED,
        "plants_per_depth": PLANTS_PER_DEPTH,
        "plant_run_histograms": plants,
        "null_seed": NULL_SEED,
        "null_exact_validation_permutations": exhaustive,
        "windows": windows,
        "verdict": verdict,
        "elapsed_seconds": time.perf_counter() - started,
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
