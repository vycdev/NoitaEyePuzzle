#!/usr/bin/env python3
"""Apply a frozen bound implementation to one pinned synthetic plant."""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
SOURCE = Path(__file__).resolve().parents[3] / "scripts/hold_occupant_bound.py"
PLANTS = PARENT / "attempt_02/plants.json"
STARTED = HERE / "STARTED.json"
EXPECTED_BOUND_SHA = "beb119a63e88dc66e9840f1e0de443a3a3295cb0997bb04b92c8a3c7dda817d0"


def sha(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


def need(ok: bool, message: str) -> None:
    if not ok:
        raise AssertionError(message)


def load_frozen_bound():
    raw = SOURCE.read_bytes()
    actual = sha(raw)
    need(actual == EXPECTED_BOUND_SHA, f"frozen bound source digest mismatch: {actual}")
    text = raw.decode("utf-8-sig")
    namespace = {"__name__": "frozen_hold_occupant_bound"}
    exec(compile(text, str(SOURCE), "exec"), namespace)
    return namespace


def verify_and_bound(plant: dict, api: dict):
    cycles = [list(map(int, cycle)) for cycle in plant["cycle_positions"]]
    lengths = list(map(len, cycles))
    need(lengths == plant["cycle_lengths"], "cycle lengths differ from frozen partition")
    hold = plant["hold_position"]
    base = plant["base_permutation_position_coordinates"]
    need(len(base) == 83 and sorted(base) == list(range(83)), "base is not a permutation")
    need(base[hold] == hold, "base does not fix held position")
    cycle_of, rank = {}, {}
    for ci, cycle in enumerate(cycles):
        for j, pos in enumerate(cycle):
            need(pos != hold and pos not in cycle_of, "held/duplicate cycle position")
            cycle_of[pos], rank[pos] = ci, j
            need(base[pos] == cycle[(j + 1) % len(cycle)], "B does not follow declared cycle order")
    need(set(cycle_of) == set(range(83)) - {hold}, "cycles do not cover every nonheld position")

    times = {i: set() for i in range(83) if i != hold}
    plain_address_union = [set() for _ in cycles]
    expected_lengths = [115, 115, 114, 114, 114, 114, 114, 114]
    need(plant["body_lengths"] == expected_lengths, "body length menu differs")
    need(len(plant["bodies"]) == 8, "expected eight synthetic bodies")
    total_events = 0
    for name, body in plant["bodies"].items():
        plain = body["plaintext_positions"]
        cipher = body["ciphertext_cards"]
        frame = body["frame_labels"]
        need(len(plain) == len(cipher) == len(frame) == expected_lengths[int(name.split("_")[1])],
             f"stream length mismatch for {name}")
        derived_times = {i: [] for i in range(83) if i != hold}
        for t, (p, f) in enumerate(zip(plain, frame)):
            need(p in plant["support_positions"] and p != hold, "plaintext outside shared support")
            need(f != hold, "frame selected held position")
            derived_times[f].append(t)
            need(cycle_of[p] == cycle_of[f], "frame/plain positions belong to different B cycles")
            moved = f
            for _ in range(t):
                moved = base[moved]
            need(moved == p, f"B^{t}(frame) recurrence mismatch at {name}:{t}")
            ci = cycle_of[p]
            plain_address_union[ci].add(rank[p])
            total_events += 1
        stored = {int(label): sorted(ts) for label, ts in body["frame_time_sets"].items()}
        need(stored == derived_times, f"stored frame-time set mismatch for {name}")
        for label, ts in derived_times.items():
            times[label].update(ts)

    need(total_events == 914, "expected 914 events per plant")
    need(all(times[label] for label in times), "some nonheld frame coordinate was not observed")
    support = set(plant["support_positions"])
    need(len(support) == 27 and hold not in support, "shared support not exactly 27 nonheld positions")
    per_cycle_actual = [len(x) for x in plain_address_union]
    per_cycle_planted = [len(support.intersection(cycle)) for cycle in cycles]
    need(all(a <= s for a, s in zip(per_cycle_actual, per_cycle_planted)), "observed support exceeds planted cycle support")
    need(sum(per_cycle_actual) <= 27 and sum(per_cycle_planted) == 27, "support total mismatch")

    evaluated = api["evaluate"](times, designated_count=8)
    baseline, enhanced = evaluated["baseline"], evaluated["enhanced"]
    need(0 <= baseline <= enhanced <= 27, "global bound ordering or known-support cap failed")
    old_table, new_table = evaluated["baseline_cycle_table"], evaluated["enhanced_cycle_table"]
    designated = evaluated["designated"]
    label_to_bit = {label: i for i, label in enumerate(designated)}
    cycle_floors = []
    for ci, cycle in enumerate(cycles):
        subset = sum(1 << label_to_bit[label] for label in cycle if label in label_to_bit)
        l = len(cycle)
        old_floor = old_table[l][subset]
        new_floor = new_table[l][subset]
        actual = per_cycle_actual[ci]
        need(old_floor is not None and new_floor is not None, "true-cycle floor was undefined")
        need(0 <= old_floor <= new_floor <= actual, f"per-cycle bound exceeds known support in cycle {ci}")
        cycle_floors.append({"cycle_index": ci, "length": l, "designated_subset_mask": subset,
                             "baseline_floor": old_floor, "enhanced_floor": new_floor,
                             "actual_union_support": actual, "planted_cycle_support": per_cycle_planted[ci]})
    return {
        "plant": plant["name"], "seed": plant["seed"], "cycle_lengths": lengths,
        "events": total_events, "actual_global_support_union": sum(per_cycle_actual),
        "baseline_global_bound": baseline, "enhanced_global_bound": enhanced,
        "designated_labels": evaluated["designated"],
        "cycle_floors": cycle_floors,
        "all_nonheld_frame_coordinates_observed": True,
        "all_914_frame_recurrences_rechecked": True,
        "all_frame_time_sets_reconstructed": True,
        "bound_status": "PASS",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("plant", choices=["eight_cycles", "long_cycle"])
    args = parser.parse_args()
    started = time.monotonic()
    protocol = json.loads(STARTED.read_text(encoding="utf-8-sig"))
    need(sha(Path(__file__).read_bytes()) == protocol["wrapper_source_sha256"], "wrapper changed after STARTED")
    bound = load_frozen_bound()
    plants_raw = PLANTS.read_bytes()
    need(sha(plants_raw) == protocol["plants_sha256"], "synthetic plant bundle hash mismatch")
    plants = json.loads(plants_raw.decode("utf-8-sig"))
    selected = next((p for p in plants if p["name"] == args.plant), None)
    need(selected is not None, "requested plant missing")
    result = verify_and_bound(selected, bound)
    elapsed = time.monotonic() - started
    if elapsed > 60:
        result["bound_status"] = "UNKNOWN_TIMEOUT"
        result["reason"] = "per-process 60-second cap exceeded"
    result.update({"elapsed_seconds": elapsed, "bound_source_sha256": EXPECTED_BOUND_SHA,
                   "plants_sha256": protocol["plants_sha256"], "actual_data_read": False})
    out = HERE / f"{args.plant}.json"
    with out.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2)
        f.write("\n")
    print(json.dumps({"plant": args.plant, "status": result["bound_status"],
                      "baseline": result["baseline_global_bound"],
                      "enhanced": result["enhanced_global_bound"],
                      "actual_support": result["actual_global_support_union"],
                      "elapsed_seconds": elapsed}, indent=2))


if __name__ == "__main__":
    main()
