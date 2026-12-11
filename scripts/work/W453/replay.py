"""Independently replay W453 from individual physical eyes and count tables."""

import csv
import json
import random
import sys
import time
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data/derived"
RESULT = ROOT / "results/work/W453/screen.json"


def physical_labels(rows):
    """Assign each eye to a triangle and digit without walking triangle stencils."""
    buckets = defaultdict(dict)
    upper = {0: (0, 0), 1: (0, 1), 2: (1, 2)}
    lower = {0: (0, 2), 1: (1, 1), 2: (1, 0)}
    for r, line in enumerate(rows):
        for c, digit in enumerate(line):
            direction, order = (upper if r % 2 == 0 else lower)[c % 3]
            slot = buckets[r // 2, c // 3, direction]
            assert order not in slot and 0 <= digit < 5
            slot[order] = (r, c, digit)

    triangles = []
    for (row_pair, _, direction), slot in sorted(buckets.items()):
        assert slot.keys() == {0, 1, 2}
        digits = [slot[i][2] for i in range(3)]
        triangles.append({
            "index": len(triangles),
            "row_pair": row_pair,
            "type": "down" if direction else "up",
            "coordinates": [list(slot[i][:2]) for i in range(3)],
            "digits": digits,
            "value": int("".join(map(str, digits)), 5),
        })
    return triangles


def load_rows():
    messages = json.loads((DATA / "messages.json").read_text(encoding="utf-8"))["messages"]
    with (DATA / "trigrams.csv").open(newline="", encoding="utf-8") as handle:
        csv_cells = {(r["message"], int(r["index"])): r for r in csv.DictReader(handle)}
    physical = {}
    for wall, message in messages.items():
        triangles = physical_labels(message["rows"])
        for index, cell in enumerate(triangles):
            expected = csv_cells.pop((wall, index))
            assert cell["row_pair"] == int(expected["row_pair"])
            assert cell["type"] == expected["type"]
            assert cell["digits"] == list(map(int, expected["digits_base5"]))
            assert cell["value"] == int(expected["value"])
        physical[wall] = triangles
    assert not csv_cells
    return physical


def repeated_runs(values, lag):
    runs = []
    start = None
    for i, (a, b) in enumerate(zip(values, values[lag:])):
        if a == b:
            if start is None:
                start = i
        elif start is not None:
            runs.append([start, start + lag, i - start])
            start = None
    if start is not None:
        runs.append([start, start + lag, len(values) - lag - start])
    return runs


def source_replay(name, spec):
    quote = spec["quote"]
    phrase = "that which is the" if name == "spaced" else "thatwhichisthe"
    locations = [i for i in range(len(quote)) if quote.startswith(phrase, i)]
    assert len(locations) == 2
    left, right = locations
    assert spec["phrase_pairs"] == [[left + i, right + i] for i in range(len(phrase))]
    all_runs = [run for lag in range(1, len(quote)) for run in repeated_runs(quote, lag)]
    longest = max(all_runs, key=lambda run: run[2])
    assert sum(run[2] == longest[2] for run in all_runs) == 1
    left, right, length = longest
    assert right - left == spec["separation"]
    assert quote[left:left + length] == spec["fragment"]
    assert spec["defining_pairs"] == [[left + i, right + i] for i in range(length)]
    used = {i for pair in spec["defining_pairs"] for i in pair}
    by_character = defaultdict(list)
    for i, char in enumerate(quote):
        if i not in used:
            by_character[char].append(i)
    predictions = [[sites[0], i] for sites in by_character.values() for i in sites[1:]]
    assert sorted(predictions, key=lambda pair: pair[1]) == spec["outside_pairs"]


def n_pairs(counts):
    return sum(n * (n - 1) // 2 for n in counts.values())


def eq_classes(values):
    groups = defaultdict(list)
    for i, value in enumerate(values):
        groups[value].append(i)
    return {tuple(indices) for indices in groups.values()}


def verify_score(spec, observed, labels):
    quote = spec["quote"]
    assert labels == observed["glyphs"]
    joint = n_pairs(Counter(zip(quote, labels)))
    splits = n_pairs(Counter(quote)) - joint
    merges = n_pairs(Counter(labels)) - joint
    assert observed["pairs"]["repeated_char_distinct_glyph"] == splits
    assert observed["pairs"]["distinct_char_repeated_glyph"] == merges
    assert observed["pairs"]["disagreements"] == splits + merges
    assert (eq_classes(quote) == eq_classes(labels)) == observed["compatible"] == (splits == merges == 0)
    discrepancies = [(a, b) for a, b in combinations(range(len(quote)), 2)
                     if (quote[a] == quote[b]) != (labels[a] == labels[b])]
    first = min(discrepancies, key=lambda pair: (pair[1], pair[0]), default=None)
    assert observed["pairs"]["first_conflict"] == (list(first) if first else None)
    for output, pairs in (("defining", "defining_pairs"), ("phrase", "phrase_pairs"),
                          ("outside", "outside_pairs"), ("left_cut", "left_cut_pairs")):
        equalities = [labels[i] == labels[j] for i, j in spec.get(pairs, [])]
        assert equalities == observed[output]
    assert len(set(labels)) == observed["distinct_glyphs"]
    return first


def replay_null(receipt, windows):
    null = receipt["null"]
    rng = random.Random(null["seed"])
    source = receipt["constraints"]
    spaced, compact = (source[name]["quote"] for name in ("spaced", "compact"))
    assert spaced.replace(" ", "") == compact
    observed_flags = []
    for window, labels in windows:
        name = window["format"]
        equal_pairs = {(a, b) for a, b in source[name]["defining_pairs"] if labels[a] == labels[b]}
        observed_flags.append((name, eq_classes(labels), equal_pairs))
    scale = {"spaced": 3, "compact": 4}  # Common denominator of 60
    eye = max(len(pairs) * scale[name] for name, _, pairs in observed_flags)
    exact_windows = exact_packets = exceedances = 0
    for _ in range(null["packets"]):
        letters = list(spaced)
        rng.shuffle(letters)
        variants = {"spaced": letters, "compact": "".join(letters).replace(" ", "")}
        partitions = {name: eq_classes(variant) for name, variant in variants.items()}
        pairs = {name: {tuple(pair) for pair in source[name]["defining_pairs"] if variant[pair[0]] == variant[pair[1]]}
                 for name, variant in variants.items()}
        count = maximum = 0
        for name, partition, eye_pairs in observed_flags:
            count += partitions[name] == partition
            maximum = max(maximum, len(eye_pairs & pairs[name]) * scale[name])
        exact_windows += count
        exact_packets += count > 0
        exceedances += maximum >= eye
    assert exact_packets == null["exact_packets"]
    assert exact_windows == null["exact_windows"]
    assert exceedances == null["fragment_exceedances"]
    return {"packets": null["packets"], "exact_packets": exact_packets, "fragment_exceedances": exceedances}


def main(started_utc):
    start = time.perf_counter()
    receipt = json.loads(RESULT.read_text(encoding="utf-8"))
    constraints = receipt["constraints"]
    plant_cases = 0
    for name, spec in constraints.items():
        source_replay(name, spec)
        for case in ("literal", "split", "merge"):
            observed = receipt["plants"][name][case]
            verify_score(spec, observed, observed["glyphs"])
            assert observed["compatible"] == (case == "literal")
            plant_cases += 1

    physical = load_rows()
    replayed = []
    forecast_edges = Counter()
    for window in receipt["windows"] + receipt["published_context"]:
        spec = constraints[window["format"]]
        wall = physical[window["wall"]]
        end = len(wall) - window["inset"]
        begin = end - len(spec["quote"])
        assert window["raw_window"] == [begin, end]
        assert window["body_window"] == [begin - 1, end - 1]
        cells = wall[begin:end]
        labels = [cell["value"] for cell in cells]
        first = verify_score(spec, window, labels)
        assert [cells[i] for i in first or []] == window["first_conflict_triangles"]
        runs = repeated_runs(labels, spec["separation"])
        longest = max((run[2] for run in runs), default=0)
        assert [run for run in runs if run[2] == longest] == window["longest_runs_at_registered_lag"]
        for field in ("defining_pairs", "phrase_pairs", "outside_pairs", "left_cut_pairs"):
            forecast_edges[field] += len(spec.get(field, []))
        replayed.append((window, labels))

    randomization = replay_null(receipt, replayed[:receipt["menu_size"]])
    print(json.dumps({
        "started_utc": started_utc,
        "elapsed_seconds": time.perf_counter() - start,
        "physical_trigrams": sum(map(len, physical.values())),
        "covered_window_cells": sum(len(labels) for _, labels in replayed),
        "placements": len(replayed),
        "forecast_edges": dict(forecast_edges),
        "plant_cases": plant_cases,
        "randomization": randomization,
    }, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
