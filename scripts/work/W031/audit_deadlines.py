#!/usr/bin/env python3
"""Verify the sorted chart with synthetic and independent prefix-union checks."""

import csv
import itertools
import json
import sys
import time

import screen_deadlines as screen


def has_injective_chart(deadlines, cap):
    indices = range(cap + max(deadlines, default=0))
    for chart in itertools.permutations(indices, len(deadlines)):
        if all(index < cap + deadline for index, deadline in zip(chart, deadlines)):
            return True
    return False


def tiny_charts():
    cases = 0
    for size in range(5):
        for deadlines in itertools.product(range(4), repeat=size):
            profile = {
                label: screen.Occurrence(deadline, "plant", label)
                for label, deadline in enumerate(deadlines)
            }
            ranked = screen.ordered(profile)
            minimum = screen.minimum_seed(ranked)
            for cap in range(1, 5):
                assert (minimum <= cap) == has_injective_chart(deadlines, cap)
                overfull = screen.first_overfull(ranked, cap)
                cumulative = [
                    deadline for deadline in range(4)
                    if sum(value <= deadline for value in deadlines) > cap + deadline
                ]
                assert (overfull[0] if overfull else None) == next(iter(cumulative), None)
                cases += 1
    return cases


def greedy_encode(source, seed_size):
    table = {(symbol,): symbol for symbol in range(seed_size)}
    phrase = ()
    output = []
    for symbol in source:
        extended = (*phrase, symbol)
        if extended in table:
            phrase = extended
        else:
            output.append(table[phrase])
            table[extended] = len(table)
            phrase = (symbol,)
    if phrase:
        output.append(table[phrase])
    return output


def greedy_decode(codes, seed_size):
    table = [(symbol,) for symbol in range(seed_size)]
    previous = ()
    source = []
    next_cases = 0
    for code in codes:
        assert 0 <= code <= len(table)
        if code == len(table):
            assert previous
            phrase = (*previous, previous[0])
            next_cases += 1
        else:
            phrase = table[code]
        if previous:
            table.append((*previous, phrase[0]))
        source.extend(phrase)
        previous = phrase
    return tuple(source), next_cases


def literal_plant(seed_size):
    alphabet = tuple(range(seed_size))
    markers = (7, 9)
    segments = {
        "P1": [(0,) * 23 + alphabet * 3, *((symbol,) for symbol in alphabet)],
        "P2": [
            (), (0,) * 17 + alphabet[::-1] * 3, (), (seed_size - 1,) * 25,
            alphabet * 4, (),
        ],
    }
    stats = {"seed_size": seed_size, "segments": 0, "data_codes": 0, "next_index": 0}
    for omitted, step in itertools.product(screen.OMISSIONS, (1, -1)):
        profiles = {}
        for name, sources in segments.items():
            stream = []
            for segment, source in enumerate(sources):
                if segment:
                    stream.append(markers[(segment - 1) % len(markers)])
                codes = greedy_encode(source, seed_size)
                decoded, next_cases = greedy_decode(codes, seed_size)
                assert decoded == source
                assert greedy_encode(decoded, seed_size) == codes
                stats["segments"] += 1
                stats["data_codes"] += len(codes)
                stats["next_index"] += next_cases
                # The leading Clear in P2 leaves no data code to omit.
                visible = codes[omitted:] if segment == 0 else codes
                stream.extend(100 + 5 * code for code in visible)
            stored = {name: stream[::step]}
            cells = screen.orient(stored, step)[name]
            profile = screen.first_uses(name, cells, markers, omitted)
            assert all(
                (label - 100) // 5 < seed_size + occurrence.deadline
                for label, occurrence in profile.items()
            )
            profiles[name] = profile
        assert screen.minimum_seed(screen.ordered(profiles["P1"])) == seed_size
        common = screen.ordered(screen.pool(profiles.values()))
        assert screen.minimum_seed(common) == seed_size
        assert screen.first_overfull(common, seed_size) is None
        assert screen.first_overfull(common, seed_size - 1)[0] == 0
    assert stats["next_index"] > 0
    return stats


def hand_controls():
    markers = (8, 9)
    bodies = {"P1": [9, 0, 1, 8, 2, 3, 9]}
    cells = screen.orient(bodies, 1)["P1"]
    for omitted in screen.OMISSIONS:
        ranked = screen.ordered(screen.first_uses("P1", cells, markers, omitted))
        assert screen.minimum_seed(ranked) == 3
        deadline, entries = screen.first_overfull(ranked, 2)
        assert deadline == 1
        assert [(label, occurrence.cell) for label, occurrence in entries] == [
            (0, 1), (2, 4), (1, 2), (3, 5),
        ]

    bodies = {"P1": [8, 10, 9, 11], "P2": [8, 12, 9, 13]}
    for omitted in screen.OMISSIONS:
        local = [
            screen.first_uses(name, cells, markers, omitted)
            for name, cells in screen.orient(bodies, 1).items()
        ]
        assert [screen.minimum_seed(screen.ordered(profile)) for profile in local] == [2, 2]
        shared = screen.ordered(screen.pool(local))
        assert screen.minimum_seed(shared) == 4
        assert screen.first_overfull(shared, 2)[0] == 0

    # One initial omission can loosen a real bound, while a later Clear removes it.
    cells = tuple(enumerate([0, 8, 1]))
    minima = [
        screen.minimum_seed(
            screen.ordered(screen.first_uses("P1", cells, markers, omitted))
        )
        for omitted in screen.OMISSIONS
    ]
    assert minima == [2, 1]
    return {
        "early_failure": {"seed_cap": 2, "deadline": 1, "due": 4, "minimum_seed": 3},
        "pooling_failure": {"seed_cap": 2, "body_minima": [2, 2], "shared_minimum": 4},
        "omission_minima": minima,
    }


def controls():
    start = time.perf_counter()
    receipt = {
        "tiny_chart_comparisons": tiny_charts(),
        "literal_plants": [literal_plant(size) for size in (2, 27, 30)],
        "hand_controls": hand_controls(),
        "passed": True,
        "elapsed_seconds": time.perf_counter() - start,
    }
    screen.write_json("controls.json", receipt)
    print(f"Controls passed: {receipt['tiny_chart_comparisons']} exhaustive chart comparisons")


def evidence_layers(bodies, direction, markers, omitted):
    oriented = {
        name: list(enumerate(body))[::screen.w008.DIRECTIONS[direction]]
        for name, body in bodies.items()
    }
    layers = {}
    positions = {}
    for name, cells in oriented.items():
        boundaries = [-1, *(i for i, (_, label) in enumerate(cells) if label in markers)]
        boundaries.append(len(cells))
        layers[name] = {}
        for segment, (start, stop) in enumerate(zip(boundaries, boundaries[1:])):
            offset = omitted if segment == 0 else 0
            for deadline, (cell, label) in enumerate(cells[start + 1:stop], offset):
                layers[name].setdefault(deadline, set()).add(label)
                positions[name, cell] = (label, deadline)
    return layers, positions


def cumulative_sizes(*layers):
    due = set()
    curves = {}
    first = {}
    for deadline in sorted(set().union(*layers)):
        newly_due = set().union(*(layer.get(deadline, ()) for layer in layers)) - due
        first.update(dict.fromkeys(newly_due, deadline))
        due.update(newly_due)
        curves[deadline] = len(due)
    return curves, first


def witness_lookup(omitted, cap):
    path = screen.OUTPUT / f"overfull_h{omitted}_D{cap}.csv"
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    entries = {
        (row["direction"], (int(row["clear_1"]), int(row["clear_2"])), row["scope"]): row
        for row in rows
    }
    assert len(entries) == len(rows)
    return entries


def replay_witness(row, due_by_label, positions, deadline, cap, scope):
    assert int(row["deadline"]) == deadline
    assert int(row["capacity"]) == cap + deadline
    assert int(row["due"]) == cap + deadline + 1
    seen = set()
    for text in row["binding_occurrences"].split():
        label_text, location = text.split("@")
        name, cell = location.split(":")
        label = int(label_text)
        assert scope == "shared" or name == scope
        assert label not in seen
        assert positions[name, int(cell)] == (label, due_by_label[label])
        assert due_by_label[label] <= deadline
        seen.add(label)
    assert len(seen) == cap + deadline + 1
    return len(seen)


def replay():
    start = time.perf_counter()
    bodies, digest = screen.w008.load_bodies()
    rows = json.loads((screen.OUTPUT / "eye_minima.json").read_text(encoding="utf-8"))
    prior = json.loads(screen.W008_RECEIPT.read_text(encoding="utf-8"))
    expected = {
        (direction, tuple(pair))
        for direction in screen.w008.DIRECTIONS for pair in prior["eye_surviving_pairs"]
    }
    assert len(expected) == len(rows) == 112
    assert {(row["direction"], tuple(row["markers"])) for row in rows} == expected

    charts = 0
    certificates = 0
    witness_cells = 0
    for omitted in screen.OMISSIONS:
        witnesses = {cap: witness_lookup(omitted, cap) for cap in screen.CAPS}
        for row in rows:
            direction, markers = row["direction"], tuple(row["markers"])
            layers, positions = evidence_layers(bodies, direction, markers, omitted)
            expected_minima = row["minima"][str(omitted)]
            actual_minima = {}
            for scope in (*bodies, "shared"):
                inputs = layers.values() if scope == "shared" else [layers[scope]]
                curves, first = cumulative_sizes(*inputs)
                seed_minimum = max(1, max((size - j for j, size in curves.items()), default=0))
                actual_minima[scope] = seed_minimum
                charts += 1
                for cap, table in witnesses.items():
                    deadline = next((j for j, size in curves.items() if size > cap + j), None)
                    witness = table.pop((direction, markers, scope), None)
                    assert (deadline is None) == (witness is None)
                    if witness is not None:
                        witness_cells += replay_witness(
                            witness, first, positions, deadline, cap, scope
                        )
                        certificates += 1
            assert expected_minima["shared"] == actual_minima.pop("shared")
            assert expected_minima["per_body_minima"] == actual_minima
            assert expected_minima["per_body"] == max(actual_minima.values())
        assert all(not table for table in witnesses.values())

    receipt = {
        "input_sha256": digest,
        "chart_profiles": charts,
        "seed_cap_checks": charts * len(screen.CAPS),
        "certificates": certificates,
        "witness_cells": witness_cells,
        "passed": True,
        "elapsed_seconds": time.perf_counter() - start,
    }
    screen.write_json("replay.json", receipt)
    print(f"Replayed {charts} Eye chart profiles and {certificates} overfull certificates")


if __name__ == "__main__":
    {"controls": controls, "replay": replay}[sys.argv[1]]()
