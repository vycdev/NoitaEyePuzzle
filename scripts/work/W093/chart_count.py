"""Bound the minimum number of fixed phase-chart books per alphabet cap."""

from collections import Counter
import itertools
import json
from pathlib import Path
import random
import time

from frontier import actual_min, protocol, random_packet
from packed import Lanes, search
from phase import literal_support
from pooling import restrict
from screen import OUT, PERIODS, body_masks, load_eyes, record, sha, utc
from two_books import known_from_pooling, mask, members


CAPS = (32, 30, 26)


def discrete_partition(size, allowed):
    """Minimum cover by disjoint allowed groups, or size+1 for impossibility."""
    full = (1 << size) - 1
    costs = [0] + [size + 1] * full
    predecessor = [0] * (full + 1)
    for remaining in range(1, full + 1):
        smallest = remaining & -remaining
        group = remaining
        while group:
            if group & smallest and group in allowed:
                cost = 1 + costs[remaining ^ group]
                if cost < costs[remaining]:
                    costs[remaining] = cost
                    predecessor[remaining] = group
            group = (group - 1) & remaining
    current = full
    solution = []
    while predecessor[current]:
        group = predecessor[current]
        solution.append(group)
        current ^= group
    return costs[full], solution


def group_data(facts, alphabet, group):
    direct = facts.get((alphabet, group))
    if direct:
        return direct
    for (cap, used), item in facts.items():
        state = item["status"]
        if state == "absent" and alphabet <= cap and used & group == used:
            return item
        if state == "feasible" and alphabet >= cap and used & group == group:
            return {**item, "parent": used}
    return {"status": "unknown"}


def bracket(packet, period, cap, facts, old_lower):
    status = {group: group_data(facts, cap, group) for group in range(1, 1 << len(packet))}
    positive = {group for group, result in status.items() if result["status"] == "feasible"}
    possible = {group for group, result in status.items() if result["status"] != "absent"}
    lower, _ = discrete_partition(len(packet), possible)
    upper, groups = discrete_partition(len(packet), positive)
    lower = max(lower, old_lower)
    assert lower <= upper
    witnesses = []
    for group in groups:
        detail = status[group]
        retained = members(group, len(packet))
        parent = members(detail.get("parent", group), len(packet))
        witness = restrict(packet, retained, period, cap, parent, detail["witness"]["origins"])
        witnesses.append({"members": retained, **witness})
    return {"lower": lower, "upper": upper, "witnesses": witnesses,
            "memberships": dict(Counter(item["status"] for item in status.values()))}


def scout_groups(packet, period, cap, facts, old_lower, deadline):
    masks = body_masks(packet, period)
    lanes = Lanes(period)
    attempts = Counter()
    for body, sequence in enumerate(packet):
        phases = literal_support([sequence], period, [0])
        if max(phases) <= cap:
            detail = {"status": "feasible", "witness": {"origins": [0], "support": phases}}
        else:
            detail = {"status": "absent"}
        facts[(cap, 1 << body)] = detail
    result = bracket(packet, period, cap, facts, old_lower)
    for size in range(2, len(packet) + 1):
        if result["lower"] == result["upper"] or time.process_time() >= deadline:
            break
        for indices in itertools.combinations(range(len(packet)), size):
            if time.process_time() >= deadline:
                break
            group = mask(indices)
            if group_data(facts, cap, group)["status"] != "unknown":
                continue
            subset = [packet[index] for index in indices]
            tables = [masks[index] for index in indices]
            first = search(subset, tables, lanes, cap, min(deadline, time.process_time() + 0.30),
                           False)
            second = search(subset, tables, lanes, cap, min(deadline, time.process_time() + 0.30),
                            True)
            pair = {first["status"], second["status"]}
            assert not {"feasible", "absent"}.issubset(pair)
            if "feasible" in pair:
                legal = first if first["status"] == "feasible" else second
                support = literal_support(subset, period, legal["origins"])
                assert max(support) <= cap
                facts[(cap, group)] = {
                    "status": "feasible", "witness": {"origins": legal["origins"], "support": support},
                }
                attempts["feasible"] += 1
            elif pair == {"absent"}:
                facts[(cap, group)] = {"status": "absent"}
                attempts["absent"] += 1
            else:
                attempts["unknown"] += 1
        result = bracket(packet, period, cap, facts, old_lower)
    return {**result, "new_group_searches": dict(attempts)}


def partitions(n, index=0, groups=()):
    if index == n:
        yield groups
        return
    yield from partitions(n, index + 1, (*groups, (index,)))
    for slot, group in enumerate(groups):
        yield from partitions(n, index + 1, (*groups[:slot], (*group, index), *groups[slot + 1:]))


def qualification():
    rng = random.Random("W093|group-count-oracle")
    checks = 0
    for _ in range(32):
        period = rng.randrange(2, 5)
        packet = random_packet(rng, 3, 8)
        minima = {}
        for divide in partitions(len(packet)):
            for group in divide:
                if group not in minima:
                    minima[group] = actual_min([packet[index] for index in group], period)
        for cap in (2, 3):
            optimum = min((len(division) for division in partitions(len(packet))
                           if all(minima[group] <= cap for group in division)), default=5)
            result = scout_groups(packet, period, cap, {}, 1, float("inf"))
            assert result["lower"] == result["upper"] == optimum
            checks += 1
    constructed = []
    for period, classes in itertools.product((3, 5, 11), (2, 3)):
        packet = tuple(tuple((row + lane + body) % 26 + 26 * (body % classes)
                             for row in range(26) for lane in range(period))
                       for body in range(9))
        result = scout_groups(packet, period, 26, {}, 1, time.process_time() + 8)
        assert result["lower"] == result["upper"] == classes
        constructed.append([period, classes])
    return {"tiny_packets": 32, "tiny_cells": checks, "constructed": constructed}


def seed_from_two_books(facts, earlier):
    for cap_string, cell in earlier["cells"].items():
        cap = int(cap_string)
        for group, evidence in cell["new_evidence"].items():
            if evidence["status"] != "unknown":
                facts[(cap, int(group))] = {
                    "status": evidence["status"], "witness": evidence.get("witness")
                }
        for detail in cell.get("witness") or ():
            facts[(cap, mask(detail["members"]))] = {
                "status": "feasible", "witness": detail,
            }


def main():
    start, clock = utc(), time.perf_counter()
    controls = qualification()
    predecessor = json.loads((OUT / "two_books.json").read_text())
    pooling = json.loads((OUT / "pooling.json").read_text())
    omissions = json.loads((OUT / "omission.json").read_text())
    packet, inputs = load_eyes()
    assert predecessor["inputs_sha256"] == pooling["inputs_sha256"] == omissions["inputs_sha256"] == inputs
    short = {row["period"]: row for row in predecessor["rows"]}
    pool = {row["period"]: row for row in pooling["rows"]}
    ancestry = {row["period"]: row["including_previous_cpu_seconds"] for row in short.values()}
    ancestry.update({row["period"]: row["combined_cpu_seconds"] for row in omissions["rows"]})
    rows = []
    for period in PERIODS:
        started = time.process_time()
        deadline = started + 89.8 - ancestry[period]
        known = short[period]
        facts = known_from_pooling(pool[period])
        seed_from_two_books(facts, known)
        cells = {}
        for cap in CAPS:
            old_lower = 2
            if any(int(bound) >= cap and cell["status"] == "absent"
                   for bound, cell in known["cells"].items()):
                old_lower = 3
            cap_end = min(deadline, time.process_time() + 8)
            cells[cap] = scout_groups(packet, period, cap, facts, old_lower, cap_end)
        seconds = time.process_time() - started
        assert ancestry[period] + seconds < 90
        rows.append({"period": period, "cells": cells, "cpu_seconds": seconds,
                     "combined_cpu_seconds": ancestry[period] + seconds})
        print(period, {cap: [cell["lower"], cell["upper"]] for cap, cell in cells.items()},
              round(seconds, 3), flush=True)
    data = {"inputs_sha256": inputs, "controls": controls, "rows": rows,
            "protocol_sha256": protocol("J"), "script_sha256": sha(Path(__file__).read_bytes())}
    record(OUT / "chart_count.json", data, start, clock)


if __name__ == "__main__":
    main()
