"""Find the first short-clock support compatible with two arbitrary chart groups."""

from collections import Counter
import itertools
import json
from pathlib import Path
import random
import time

from frontier import actual_min, protocol, random_packet
from phase import literal_support
from pooling import EAST, WEST, direct, membership as test_group, restrict
from screen import OUT, PERIODS, load_eyes, record, sha, utc


def mask(indices):
    return sum(1 << index for index in indices)


def members(bits, size):
    return tuple(index for index in range(size) if bits & (1 << index))


def partitions(packet):
    size = len(packet)
    full = (1 << size) - 1
    splits = []
    for left in range(1, full, 2):
        right = full ^ left
        sides = (members(left, size), members(right, size))
        lengths = [sum(len(packet[index]) for index in side) for side in sides]
        key = (abs(len(sides[0]) - len(sides[1])), abs(lengths[0] - lengths[1]), *sides)
        sides = tuple(sorted(sides, key=lambda group: (-len(group),
                                                       -sum(len(packet[i]) for i in group), group)))
        splits.append((key, tuple(map(mask, sides))))
    return [split for _, split in sorted(splits)]


def known_from_pooling(pool):
    full = (1 << 9) - 1
    known = {(32, full): {"status": "absent", "method": "baseline nine-body"},
             (30, full): {"status": "absent", "method": "baseline nine-body"}}
    for row in pool["subsets"]:
        if row["status"] != "unknown":
            known[(32, full ^ mask(row["omitted"]))] = {
                "status": row["status"], "method": "pooling receipt", "witness": row.get("witness")
            }
    for cap, group in itertools.product((30, 32), (EAST, WEST)):
        detail = pool["geography"][f"{cap}/{'E' if group == EAST else 'W'}"]
        if detail["status"] != "unknown":
            known[(cap, mask(group))] = {
                "status": detail["status"], "method": "geography receipt", "witness": detail["witness"]
            }
    return known


def evaluate(packet, period, cap, known, deadline, per_route=0.30):
    n = len(packet)
    memo = {}
    evidence = {}

    def membership(group):
        prior = memo.get(group)
        if prior and prior["status"] != "unknown":
            return prior
        if (cap, group) in known:
            detail = known[cap, group]
            memo[group] = detail
            return detail
        subset = members(group, n)
        for (alphabet, other), result in known.items():
            status = result["status"]
            if status == "absent" and alphabet >= cap and other & group == other:
                detail = {"status": "absent", "method": "absent subset",
                          "certificate": (alphabet, other)}
                break
            if status == "feasible" and alphabet <= cap and other & group == group:
                witness = restrict(packet, subset, period, cap, members(other, n),
                                   result["witness"]["origins"])
                detail = {"status": "feasible", "method": "witness restriction",
                          "certificate": (alphabet, other), "witness": witness}
                break
        else:
            if prior:
                return prior
            if time.process_time() >= deadline:
                return {"status": "unknown", "method": "period allowance"}
            if per_route == 0.30:
                detail = direct(packet, subset, period, cap, deadline)
            else:
                raw = test_group(packet, subset, period, cap, deadline, per_route)
                detail = {"status": raw["status"], "method": "two searches",
                          "witness": next(iter(raw["witnesses"]), None)}
            if detail["status"] != "unknown":
                known[cap, group] = detail
        evidence[group] = detail
        memo[group] = detail
        return detail

    for pair in itertools.combinations(range(n), 2):
        membership(mask(pair))

    counts = Counter()
    leaves = {}
    splits = partitions(packet)
    witness = None
    status = "unknown"
    for first, second in splits:
        a = membership(first)
        if a["status"] == "absent":
            counts["absent"] += 1
            leaves[first] = leaves.get(first, 0) + 1
            continue
        b = membership(second)
        if b["status"] == "absent":
            counts["absent"] += 1
            leaves[second] = leaves.get(second, 0) + 1
        elif a["status"] == b["status"] == "feasible":
            counts["feasible"] += 1
            status = "feasible"
            witness = []
            for group, result in ((first, a), (second, b)):
                chosen = members(group, n)
                offsets = result["witness"]["origins"]
                support = literal_support([packet[index] for index in chosen], period, offsets)
                assert max(support) <= cap
                witness.append({"members": chosen, "origins": offsets, "support": support})
            break
        else:
            counts["unknown"] += 1
    if counts["absent"] == len(splits):
        status = "absent"
    return {"status": status, "partition_counts": dict(counts),
            "unvisited": len(splits) - sum(counts.values()), "witness": witness,
            "absent_group_counts": leaves, "new_evidence": evidence}


def qualification():
    fixed = []
    for period, classes in itertools.product((3, 5, 11), (2, 3)):
        packet = tuple(tuple((row + lane + body) % 26 + 26 * (body % classes)
                             for row in range(26) for lane in range(period))
                       for body in range(9))
        expected = "feasible" if classes == 2 else "absent"
        result = evaluate(packet, period, 30, {}, float("inf"))
        assert result["status"] == expected
        fixed.append({"period": period, "chart_groups": classes, "expected": expected})
    rng = random.Random("W093|two-books-oracle")
    successes = 0
    for _ in range(30):
        period, cap = rng.randrange(2, 5), rng.randrange(2, 4)
        packet = random_packet(rng, 3, 8)
        actual = False
        for split in range(1, 15, 2):
            left = [body for index, body in enumerate(packet) if split & (1 << index)]
            right = [body for index, body in enumerate(packet) if not split & (1 << index)]
            if max(actual_min(left, period), actual_min(right, period)) <= cap:
                actual = True
        result = evaluate(packet, period, cap, {}, float("inf"), per_route=float("inf"))
        assert result["status"] == ("feasible" if actual else "absent")
        successes += actual
    return {"fixed_packets": fixed, "tiny_packets": 30, "tiny_feasible": successes}


def main():
    start, clock = utc(), time.perf_counter()
    controls = qualification()
    baseline = json.loads((OUT / "eyes.json").read_text())
    pooling = json.loads((OUT / "pooling.json").read_text())
    minimum = json.loads((OUT / "minimum.json").read_text())
    packet, inputs = load_eyes()
    assert baseline["inputs_sha256"] == pooling["inputs_sha256"] == minimum["inputs_sha256"] == inputs
    ancestry = {row["period"]: row["cpu_seconds"] + row["baseline_and_pooling_cpu_seconds"]
                for row in minimum["rows"]}
    previously = {row["period"]: row for row in pooling["rows"]}
    rows = []
    for period in PERIODS:
        began = time.process_time()
        deadline = began + 89.5 - ancestry[period]
        known = known_from_pooling(previously[period])
        cells = {}
        for cap in (32, 30):
            cell_start = time.process_time()
            cell = evaluate(packet, period, cap, known, min(deadline, cell_start + 12))
            cell["cpu_seconds"] = time.process_time() - cell_start
            cells[cap] = cell
        elapsed = time.process_time() - began
        assert elapsed + ancestry[period] < 90
        rows.append({"period": period, "cells": cells, "cpu_seconds": elapsed,
                     "including_previous_cpu_seconds": elapsed + ancestry[period]})
        print(period, {cap: cell["status"] for cap, cell in cells.items()}, round(elapsed, 3),
              flush=True)
    data = {"inputs_sha256": inputs, "controls": controls, "rows": rows,
            "protocol_sha256": protocol("E"), "script_sha256": sha(Path(__file__).read_bytes())}
    record(OUT / "two_books.json", data, start, clock)


if __name__ == "__main__":
    main()
