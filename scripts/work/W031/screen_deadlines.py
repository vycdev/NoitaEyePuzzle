#!/usr/bin/env python3
"""Screen the W008 two-Clear survivors by compact LZW index availability."""

import csv
import itertools
import json
import random
import sys
import time
from pathlib import Path
from typing import NamedTuple


ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / "results/work/W031"
W008_RECEIPT = ROOT / "results/work/W008/screen.json"
EXPECTED_SURVIVORS = 56
CAPS = (27, 30)
OMISSIONS = (0, 1)
NULL_SEED = 20261203031
NULL_REPLICATES = 199
WITNESS_FIELDS = (
    "direction", "clear_1", "clear_2", "scope", "deadline", "due",
    "capacity", "binding_occurrences",
)

sys.path.insert(0, str(ROOT / "scripts/work/W008"))
import screen_clear as w008


class Occurrence(NamedTuple):
    deadline: int
    body: str
    cell: int


def orient(bodies, step):
    return {
        name: tuple(enumerate(body))[::step] for name, body in bodies.items()
    }


def first_uses(body, cells, markers, omitted):
    deadlines = {}
    position = omitted
    for cell, label in cells:
        if label in markers:
            position = 0
        else:
            previous = deadlines.get(label)
            if previous is None or position < previous.deadline:
                deadlines[label] = Occurrence(position, body, cell)
            position += 1
    return deadlines


def pool(profiles):
    deadlines = {}
    for profile in profiles:
        for label, occurrence in profile.items():
            previous = deadlines.get(label)
            if previous is None or occurrence.deadline < previous.deadline:
                deadlines[label] = occurrence
    return deadlines


def ordered(profile):
    return sorted(profile.items(), key=lambda entry: (entry[1].deadline, entry[0]))


def minimum_seed(ranked):
    shortages = (
        rank - occurrence.deadline
        for rank, (_, occurrence) in enumerate(ranked, 1)
    )
    return max(1, max(shortages, default=0))


def first_overfull(ranked, cap):
    for rank, (_, occurrence) in enumerate(ranked, 1):
        if rank > cap + occurrence.deadline:
            return occurrence.deadline, ranked[:rank]
    return None


def witness_row(direction, markers, scope, overfull, cap):
    deadline, entries = overfull
    cells = " ".join(
        f"{label}@{occurrence.body}:{occurrence.cell}" for label, occurrence in entries
    )
    assert len(entries) == cap + deadline + 1
    return direction, *markers, scope, deadline, len(entries), cap + deadline, cells


def chart_minima(profiles, direction, markers, omitted, witnesses):
    ordered_profiles = {name: ordered(profile) for name, profile in profiles.items()}
    ordered_profiles["shared"] = ordered(pool(profiles.values()))
    minima = {}
    for scope, ranked in ordered_profiles.items():
        minimum = minimum_seed(ranked)
        minima[scope] = minimum
        for cap in CAPS:
            overfull = first_overfull(ranked, cap)
            assert (overfull is None) == (minimum <= cap)
            if overfull is not None:
                witnesses[omitted, cap].append(
                    witness_row(direction, markers, scope, overfull, cap)
                )
    return {
        "per_body_minima": {name: minima[name] for name in profiles},
        "per_body": max(minima[name] for name in profiles),
        "shared": minima["shared"],
    }


def availability_rows(bodies, marker_pairs):
    witnesses = {entry: [] for entry in itertools.product(OMISSIONS, CAPS)}
    rows = []
    for direction, step in w008.DIRECTIONS.items():
        oriented = orient(bodies, step)
        for markers in marker_pairs:
            minima = {}
            for omitted in OMISSIONS:
                profiles = {
                    name: first_uses(name, cells, markers, omitted)
                    for name, cells in oriented.items()
                }
                minima[str(omitted)] = chart_minima(
                    profiles, direction, markers, omitted, witnesses
                )
            for scope in ("per_body", "shared"):
                assert minima["1"][scope] <= minima["0"][scope]
            rows.append({"direction": direction, "markers": markers, "minima": minima})
    return rows, witnesses


def survives_cap(oriented, markers, cap):
    for name, cells in oriented.items():
        profile = first_uses(name, cells, markers, omitted=1)
        deadlines = sorted(occurrence.deadline for occurrence in profile.values())
        if any(rank > cap + deadline for rank, deadline in enumerate(deadlines, 1)):
            return False
    return True


def w008_survivors(bodies, pairs, memberships):
    forward, _ = w008.scan_intervals(bodies, memberships, len(pairs), 1)
    reverse, _ = w008.scan_intervals(bodies, memberships, len(pairs), -1)
    assert forward == reverse
    return [pair for index, pair in enumerate(pairs) if forward & (1 << index)]


def count_pairs(bodies, marker_pairs, cap):
    oriented = [orient(bodies, step) for step in w008.DIRECTIONS.values()]
    return sum(
        any(survives_cap(view, markers, cap) for view in oriented)
        for markers in marker_pairs
    )


def null_screen(bodies, pairs, memberships):
    rng = random.Random(NULL_SEED)
    packets = []
    for _ in range(NULL_REPLICATES):
        shuffled, proposals = w008.shuffle_bodies(bodies, rng)
        surviving = w008_survivors(shuffled, pairs, memberships)
        packets.append({
            "proposals": proposals,
            "w008_pairs": len(surviving),
            "w031_pairs": count_pairs(shuffled, surviving, max(CAPS)),
        })
    return packets


def write_json(name, data):
    (OUTPUT / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def save_eye(rows, witnesses):
    write_json("eye_minima.json", rows)
    for (omitted, cap), entries in witnesses.items():
        with (OUTPUT / f"overfull_h{omitted}_D{cap}.csv").open(
            "w", encoding="utf-8", newline=""
        ) as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(WITNESS_FIELDS)
            writer.writerows(entries)


def main():
    controls = json.loads((OUTPUT / "controls.json").read_text(encoding="utf-8"))
    assert controls["passed"]
    start = time.perf_counter()
    bodies, digest = w008.load_bodies()
    prior = json.loads(W008_RECEIPT.read_text(encoding="utf-8"))
    assert digest == prior["input_sha256"]
    pairs, memberships = w008.candidate_menu(
        sorted({label for body in bodies.values() for label in body})
    )
    assert len(pairs) == prior["marker_pairs_per_direction"] == 3403
    surviving = w008_survivors(bodies, pairs, memberships)
    assert len(surviving) == EXPECTED_SURVIVORS
    assert surviving == [tuple(pair) for pair in prior["eye_surviving_pairs"]]
    rows, witnesses = availability_rows(bodies, surviving)
    eye_count = len({
        row["markers"] for row in rows if row["minima"]["1"]["per_body"] <= max(CAPS)
    })
    assert eye_count == count_pairs(bodies, surviving, max(CAPS))
    save_eye(rows, witnesses)
    eye_seconds = time.perf_counter() - start

    nulls = null_screen(bodies, pairs, memberships)
    tail = sum(packet["w031_pairs"] >= eye_count for packet in nulls)
    receipt = {
        "input_sha256": digest,
        "body_lengths": {name: len(body) for name, body in bodies.items()},
        "w008_pairs_per_direction": len(pairs),
        "w008_eye_survivors": len(surviving),
        "w031_eye_pairs": eye_count,
        "eye_rows": len(rows),
        "omissions": OMISSIONS,
        "seed_caps": CAPS,
        "eye_witness_counts": {
            f"h{omitted}_D{cap}": len(entries)
            for (omitted, cap), entries in witnesses.items()
        },
        "null_seed": NULL_SEED,
        "nulls": nulls,
        "null_tie_or_exceed": tail,
        "upper_tail_plus_one": (tail + 1) / (len(nulls) + 1),
        "eye_seconds": eye_seconds,
        "elapsed_seconds": time.perf_counter() - start,
    }
    write_json("screen.json", receipt)
    print(f"Eye marker pairs at D≤30 with per-body charts: {eye_count}/{len(surviving)}")
    print(f"Null tie or exceed: {tail}/{len(nulls)}, p={(tail + 1) / (len(nulls) + 1):.3f}")
    print(f"Elapsed: {receipt['elapsed_seconds']:.3f} s")


if __name__ == "__main__":
    main()
