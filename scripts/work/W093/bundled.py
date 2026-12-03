"""Bundle all one- or two-body omissions into a single packed capacity search."""

from itertools import combinations
import json
from pathlib import Path
import random
import time

from frontier import actual_min, protocol, scout
from packed import Lanes
from phase import BudgetExpired, literal_support, normalize
from screen import OUT, body_masks, load_eyes, popcount, record, sha, utc


PERIODS = (14, 15, 16)


def checked_witness(packet, period, origins_by_index, bound):
    retained = tuple(sorted(origins_by_index))
    origins = normalize([origins_by_index[index] for index in retained], period)
    support = literal_support([packet[index] for index in retained], period, origins)
    assert max(support) <= bound
    return {"retained": retained, "origins": origins, "support": support}


def bundled(packet, masks, lanes, cap, target, deadline, reverse):
    count = lanes.multiply_counts if reverse else lanes.add_counts
    high = lanes.high_count_bits
    bias = (127 - cap) * lanes.lane_starts
    packed = tuple(lanes.pack(table) for table in masks)
    if reverse:
        order = tuple(reversed(range(len(packet))))
    else:
        order = sorted(range(len(packet)), key=lambda index: -sum(map(popcount, masks[index])))
    alternatives = {}
    choices = tuple(reversed(range(lanes.period))) if reverse else tuple(range(lanes.period))
    for index in order:
        orientations = {}
        for offset in choices:
            orientations.setdefault(lanes.rotate(packed[index], offset), offset)
        alternatives[index] = tuple(orientations.items())
    chosen = {}
    failed = set()
    attempts = 0

    def visit(depth, occupancy):
        nonlocal attempts
        if time.process_time() >= deadline:
            raise BudgetExpired
        if len(chosen) == target:
            return True
        key = depth, len(chosen), occupancy
        if key in failed:
            return False
        index = order[depth]
        moves = alternatives[index] if chosen else ((packed[index], 0),)
        for word, offset in moves:
            attempts += 1
            union = occupancy | word
            if (count(union) + bias) & high:
                continue
            chosen[index] = offset
            if visit(depth + 1, union):
                return True
            del chosen[index]
        if len(order) - depth > target - len(chosen) and visit(depth + 1, occupancy):
            return True
        failed.add(key)
        return False

    try:
        witness = visit(0, 0)
        state = "feasible" if witness else "absent"
    except BudgetExpired:
        witness, state = False, "unknown"
    if time.process_time() >= deadline:
        witness, state = False, "unknown"
    return {"status": state, "attempts": attempts, "failed_states": len(failed),
            "witness": checked_witness(packet, lanes.period, chosen, cap) if witness else None}


def oracle():
    rng = random.Random("W093|omission-oracle")
    cases = 0
    feasible = 0
    for _ in range(48):
        period = rng.randrange(2, 5)
        packet = tuple(tuple(rng.randrange(5) for _ in range(rng.randrange(3, 9)))
                       for _ in range(5))
        masks = body_masks(packet, period)
        lanes = Lanes(period)
        for target in (4, 3):
            optimum = min(actual_min(subset, period) for subset in combinations(packet, target))
            for bound in (2, 3):
                expected = "feasible" if optimum <= bound else "absent"
                for reverse in (False, True):
                    result = bundled(packet, masks, lanes, bound, target, float("inf"), reverse)
                    assert result["status"] == expected
                cases += 1
                feasible += expected == "feasible"
    return {"packets": 48, "cells": cases, "feasible": feasible}


def evaluate(packet, period, ancestry):
    began = time.process_time()
    deadline = began + 89.5 - ancestry
    masks = body_masks(packet, period)
    lanes = Lanes(period)
    data = {}
    for target in (8, 7):
        if target == 7 and data[8]["status"] == "feasible":
            witness = data[8]["witness"]
            kept = dict(zip(witness["retained"][:7], witness["origins"][:7]))
            data[target] = {"status": "feasible", "witness": checked_witness(packet, period, kept, 32),
                            "method": "witness restriction"}
            continue
        now = time.process_time()
        target_end = now + (deadline - now) / (target - 6)
        probe_end = min(now + 0.75, now + (target_end - now) / 2)
        candidates = sorted(combinations(range(9), target),
                            key=lambda group: (sum(len(packet[index]) for index in group), group))
        witness = None
        seen = 0
        for group in candidates:
            if time.process_time() >= probe_end:
                break
            subset = [packet[index] for index in group]
            current = scout(subset, period, [masks[index] for index in group], probe_end)
            seen += 1
            if current["maximum"] <= 32:
                witness = checked_witness(packet, period, dict(zip(group, current["origins"])), 32)
                break
        if witness:
            data[target] = {"status": "feasible", "witness": witness, "subsets_scouted": seen}
            continue

        middle = (time.process_time() + target_end) / 2
        routes = [bundled(packet, masks, lanes, 32, target, middle, False)]
        if routes[0]["status"] != "feasible":
            routes.append(bundled(packet, masks, lanes, 32, target, target_end, True))
        candidates = [route["witness"] for route in routes if route["status"] == "feasible"]
        absences = sum(route["status"] == "absent" for route in routes)
        assert not candidates or not absences
        status = "feasible" if candidates else "absent" if absences == 2 else "unknown"
        data[target] = {"status": status, "witness": next(iter(candidates), None),
                        "routes": routes, "subsets_scouted": seen}
    if data[7]["status"] == "absent":
        assert data[8]["status"] != "feasible"
        data[8]["status"] = "absent"
        data[8]["lower_certificate"] = 7
    elapsed = time.process_time() - began
    assert ancestry + elapsed < 90
    return {"period": period, "cells": data, "cpu_seconds": elapsed,
            "combined_cpu_seconds": ancestry + elapsed}


def main():
    start, clock = utc(), time.perf_counter()
    controls = oracle()
    previous = json.loads((OUT / "two_books.json").read_text())
    packet, inputs = load_eyes()
    assert previous["inputs_sha256"] == inputs
    ancestry = {row["period"]: row["including_previous_cpu_seconds"] for row in previous["rows"]}
    rows = []
    for period in PERIODS:
        row = evaluate(packet, period, ancestry[period])
        rows.append(row)
        print(period, {target: result["status"] for target, result in row["cells"].items()},
              round(row["cpu_seconds"], 3), flush=True)
    data = {"inputs_sha256": inputs, "controls": controls, "rows": rows,
            "protocol_sha256": protocol("H"), "script_sha256": sha(Path(__file__).read_bytes())}
    record(OUT / "omission.json", data, start, clock)


if __name__ == "__main__":
    main()
