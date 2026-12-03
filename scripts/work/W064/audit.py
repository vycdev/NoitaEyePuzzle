#!/usr/bin/env python3
"""Replay availability by Hall prefixes and extension equality by ancestry."""

import json
import time
from itertools import combinations

import screen
import audit_deadlines as w031_audit


def prefix_domains(curve, deadlines, seed_size):
    """Derive supported slots and the first violated prefix for each rejection."""
    domains = {}
    rejected = {}
    for label, deadline in sorted(deadlines.items()):
        supported = []
        for slot in range(seed_size + deadline):
            obstruction = next((
                j for j, count in curve.items()
                if count - (deadline <= j) > seed_size + j - (slot < seed_size + j)
            ), None)
            if obstruction is None:
                supported.append(slot)
            else:
                rejected[label, slot] = obstruction
        domains[label] = tuple(supported)
    return domains, rejected


def ancestry(segment, forced, seed_size, position):
    """Return a terminal equality token and an ordered chain of visited cells."""
    first = {}
    for j, (_, label) in enumerate(segment):
        first.setdefault(label, j)
    path = []
    while True:
        path.append(position)
        _, label = segment[position]
        earliest = first[label]
        if earliest != position:
            position = earliest
            continue
        code = forced.get(label)
        if code is None:
            return ("phrase", position), path
        if code < seed_size:
            return ("seed", code), path
        assert 0 <= code - seed_size < position
        position = code - seed_size


def inspect_boundaries(segments, forced, seed_size):
    duplicates = []
    checks = 0
    for segment_index, segment in enumerate(segments):
        for left, right in combinations(range(len(segment) - 1), 2):
            if segment[left][1] is None or segment[left][1] != segment[right][1]:
                continue
            checks += 1
            first, left_path = ancestry(segment, forced, seed_size, left + 1)
            second, right_path = ancestry(segment, forced, seed_size, right + 1)
            if first == second:
                duplicates.append({
                    "segment": segment_index,
                    "local_boundaries": (left, right),
                    "common_ancestor": first,
                    "following_paths": (left_path, right_path),
                    "following_path_cells": [
                        [segment[position] for position in path]
                        for path in (left_path, right_path)
                    ],
                })
    return duplicates, checks


def main():
    start = time.perf_counter()
    initial = json.loads((screen.OUTPUT / "screen.json").read_text(encoding="utf-8"))
    data = screen.ROOT / "data/derived/messages.json"
    values = json.loads(data.read_text(encoding="utf-8"))["messages"]["east3"]["values"][1:]
    caps, _ = w031_audit.evidence_layers({"E3": values}, "forward", screen.MARKERS, 1)
    curve, deadlines = w031_audit.cumulative_sizes(caps["E3"])
    assert deadlines == {int(key): deadline for key, deadline in initial["deadlines"].items()}
    domains, rejected = prefix_domains(curve, deadlines, screen.D)
    assert domains == {int(key): tuple(slots) for key, slots in initial["domains"].items()}
    forced = {label: slots[0] for label, slots in domains.items() if len(slots) == 1}
    assert forced == {int(label): code for label, code in initial["forced_indices"].items()}

    cuts = [-1, *(j for j, label in enumerate(values) if label in screen.MARKERS), len(values)]
    segments = [
        [[j + 1, values[j]] for j in range(left + 1, right)]
        for left, right in zip(cuts, cuts[1:])
    ]
    segments[0].insert(0, [None, None])
    assert segments == initial["segments"]
    duplicates, checks = inspect_boundaries(segments, forced, screen.D)
    assert checks == initial["same_current_label_pairs"]
    assert [(row["segment"], tuple(row["local_boundaries"])) for row in duplicates] == [
        (row["segment"], tuple(row["local_boundaries"])) for row in initial["forced_duplicates"]
    ]

    tight = {
        j: [label for label, deadline in sorted(deadlines.items()) if deadline <= j]
        for j, count in curve.items() if count == screen.D + j
    }
    forced_alternatives = {
        label: {slot: rejected[label, slot] for slot in range(screen.D + deadlines[label])
                if slot != code}
        for label, code in forced.items()
    }
    screen.save("replay.json", {
        "compared_slots": sum(map(len, domains.values())) + len(rejected),
        "rejected_slots": len(rejected),
        "tight_prefixes": tight,
        "first_violated_deadline_for_forced_label_alternatives": forced_alternatives,
        "same_current_label_pairs": checks,
        "forced_duplicates": duplicates,
        "elapsed_seconds": time.perf_counter() - start,
    })
    print(f"Replay: {len(tight)} tight prefixes, {checks} same-code pairs, "
          f"{len(duplicates)} duplicate certificates")


if __name__ == "__main__":
    main()
