#!/usr/bin/env python3
"""Screen one two-Clear LZW setting without choosing a chart."""

import csv
import hashlib
import io
import json
import sys
import time
from itertools import combinations
from math import comb
from pathlib import Path
from typing import NamedTuple, Optional


ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / "results/work/W064"
CSV = ROOT / "data/derived/trigrams.csv"
EXPECTED_CSV_SHA256 = "5b29cbef844adecf90b8c77ee9f9a47b125c26d78c91017bce0d432a6d38a466"
MARKERS = (53, 63)
D = 30

sys.path.insert(0, str(ROOT / "scripts/work/W031"))
import screen_deadlines as w031


class Cell(NamedTuple):
    index: Optional[int]
    label: Optional[int]


def save(name, value):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / name).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def load_e3_csv():
    raw = CSV.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == EXPECTED_CSV_SHA256
    values = []
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8"))):
        if row["message"] == "east3":
            index, value = int(row["index"]), int(row["value"])
            assert index == len(values) and value == int(row["digits_base5"], 5)
            values.append(value)
    assert values[1] == 66
    return tuple(enumerate(values))


def split_cells(cells, markers, omitted):
    segments = [[Cell(None, None)] if omitted else []]
    for index, label in cells:
        if label in markers:
            segments.append([])
        else:
            segments[-1].append(Cell(index, label))
    return segments


def matches_after_reservation(limits, number_of_slots, reserved_label, reserved_slot):
    """Match the remaining nested domains, starting with the smallest."""
    free = ((1 << number_of_slots) - 1) ^ (1 << reserved_slot)
    for label, limit in limits:
        if label == reserved_label:
            continue
        allowed = free & ((1 << limit) - 1)
        if not allowed:
            return False
        free ^= allowed & -allowed
    return True


def matching_domains(deadlines, seed_size):
    limits = sorted(
        ((label, seed_size + deadline) for label, deadline in deadlines.items()),
        key=lambda item: (item[1], item[0]),
    )
    number_of_slots = max((limit for _, limit in limits), default=0)
    return {
        label: tuple(
            slot for slot in range(limit)
            if matches_after_reservation(limits, number_of_slots, label, slot)
        )
        for label, limit in limits
    }


def forced_indices(domains):
    return {label: domain[0] for label, domain in domains.items() if len(domain) == 1}


def forced_extensions(segments, forced, seed_size):
    """Connect equal first seeds using forced creation parents and code reuse."""
    duplicates = []
    checks = 0
    joins = []
    for segment_index, segment in enumerate(segments):
        component = list(range(len(segment)))
        first_occurrence = {}

        def find(position):
            while component[position] != position:
                position = component[position]
            return position

        for position, cell in enumerate(segment):
            if cell.label is None:
                continue
            earlier = first_occurrence.setdefault(cell.label, position)
            component[find(position)] = find(earlier)
            code = forced.get(cell.label)
            if code is not None and code >= seed_size:
                parent = code - seed_size
                assert parent < position
                component[find(position)] = find(parent)
                joins.append((segment_index, position, code, parent))

        for left, right in combinations(range(len(segment) - 1), 2):
            left_label = segment[left].label
            if left_label is None or left_label != segment[right].label:
                continue
            checks += 1
            if find(left + 1) == find(right + 1):
                duplicates.append((segment_index, left, right))
    return duplicates, checks, joins


def analyze(cells, markers, omitted, seed_size):
    profile = w031.first_uses("E3", cells, markers, omitted)
    deadlines = {label: entry.deadline for label, entry in profile.items()}
    domains = matching_domains(deadlines, seed_size)
    assert all(domains.values())
    segments = split_cells(cells, markers, omitted)
    duplicates, checks, joins = forced_extensions(segments, forced_indices(domains), seed_size)
    return profile, domains, segments, duplicates, checks, joins


def main():
    start = time.perf_counter()
    cells = load_e3_csv()[1:]
    profile, domains, segments, duplicates, checks, joins = analyze(cells, MARKERS, 1, D)
    forced = forced_indices(domains)
    receipt = {
        "input_sha256": EXPECTED_CSV_SHA256,
        "settings": {"body": "E3", "direction": "forward", "seed_size": D,
                     "markers": MARKERS, "dropped_csv_index": 0, "omitted_first_code": 1},
        "clear_coordinates": [(index, label) for index, label in cells if label in MARKERS],
        "segments": segments,
        "deadlines": {label: entry.deadline for label, entry in sorted(profile.items())},
        "first_use_coordinates": {label: entry.cell for label, entry in sorted(profile.items())},
        "tested_candidates": sum(D + entry.deadline for entry in profile.values()),
        "retained_candidates": sum(map(len, domains.values())),
        "domains": dict(sorted(domains.items())),
        "forced_indices": dict(sorted(forced.items())),
        "forced_parent_joins": joins,
        "total_boundary_pairs": sum(comb(max(0, len(segment) - 1), 2) for segment in segments),
        "same_current_label_pairs": checks,
        "forced_duplicates": [
            {"segment": segment, "local_boundaries": (left, right),
             "cells": (segments[segment][left:left + 2], segments[segment][right:right + 2])}
            for segment, left, right in duplicates
        ],
        "elapsed_seconds": time.perf_counter() - start,
    }
    save("screen.json", receipt)
    print(f"E3: {len(domains)} labels, {len(forced)} forced indices, "
          f"{checks} same-code boundary pairs, {len(duplicates)} forced duplicates")


if __name__ == "__main__":
    main()
