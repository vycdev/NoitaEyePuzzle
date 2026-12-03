"""Necessary orbit packing for a wrapped output-permutation chart book."""

from collections import Counter
import itertools
import json
from pathlib import Path
import random
import time

from frontier import protocol
from screen import OUT, load_eyes, popcount, record, sha, utc


PERIODS = range(17, 33)
CAPS = (26, 30, 32)
PLANTS = (17, 18, 19, 20, 23, 24, 25, 27, 28, 29, 30, 31)


def allowed_lengths(period):
    return [length for length in range(1, period + 1) if period % length == 0]


def orbit_cost(demand, period, length):
    visits = period // length
    return (demand + visits - 1) // visits


def mask_demands(packet, period, alphabet):
    per_body = []
    for body in packet:
        masks = [0] * alphabet
        for position, glyph in enumerate(body):
            masks[glyph] |= 1 << (position % period)
        per_body.append(masks)
    result = []
    limit = (1 << period) - 1
    for glyph in range(alphabet):
        masks = [table[glyph] for table in per_body]
        best = max(map(popcount, masks))
        for a, b in itertools.combinations(masks, 2):
            if a and b:
                best = max(best, min(
                    popcount(a | (((b << offset) | (b >> (period - offset))) & limit))
                    for offset in range(period)
                ))
        result.append(best)
    return result


def literal_demands(packet, period, alphabet):
    result = []
    for glyph in range(alphabet):
        residues = [{t % period for t, label in enumerate(body) if label == glyph} for body in packet]
        best = max(map(len, residues))
        for left, right in itertools.combinations(residues, 2):
            if left and right:
                best = max(best, min(
                    len(left.union({(phase + offset) % period for phase in right}))
                    for offset in range(period)
                ))
        result.append(best)
    return result


def minimum_packing(demands, period):
    ordered = sorted(demands, reverse=True)
    lengths = allowed_lengths(period)
    count = len(ordered)
    best = [count * period + 1] * count + [0]
    cuts = [0] * count
    for position in range(count - 1, -1, -1):
        for size in lengths:
            end = position + size
            if end > count:
                break
            cost = orbit_cost(ordered[position], period, size) + best[end]
            if cost < best[position]:
                best[position], cuts[position] = cost, size
    groups = []
    position = 0
    while position < count:
        size = cuts[position]
        groups.append({"length": size, "max_demand": ordered[position],
                       "sites": orbit_cost(ordered[position], period, size)})
        position += size
    assert sum(group["sites"] for group in groups) == best[0]
    return best[0], groups


def bottom_up(demands, period):
    """Count from the low-demand end and price largest demand of each new orbit."""
    best = [0]
    for size, largest in enumerate(sorted(demands), start=1):
        options = [best[size - n] + len(range(0, largest, period // n))
                   for n in range(1, size + 1) if period % n == 0]
        best.append(min(options))
    return best[-1]


def exhaustive(demands, period):
    """No sorting or consecutive-bin assumption."""
    lengths = set(allowed_lengths(period))

    def partitions(index, groups):
        if index == len(demands):
            eligible = [orbit_cost(max(g), period, len(g)) for g in groups if len(g) in lengths]
            return sum(eligible) if len(eligible) == len(groups) else float("inf")
        value = demands[index]
        new = partitions(index + 1, [*groups, [value]])
        for group in groups:
            if len(group) < period:
                group.append(value)
                new = min(new, partitions(index + 1, groups))
                group.pop()
        return new

    return partitions(0, [])


def qualification():
    rng = random.Random("W093|rotor-oracle")
    for _ in range(64):
        period = rng.randrange(2, 9)
        demands = [rng.randrange(1, period + 1) for _ in range(rng.randrange(3, 9))]
        best, _ = minimum_packing(demands, period)
        assert best == exhaustive(demands, period) == bottom_up(demands, period)

    special = (0, 2, 4, 6, 0, 1, 3, 5, 7, 2)
    assert all(len(set(special[phase::5])) <= 2 for phase in range(5))
    special_demands = mask_demands([special], 5, 8)
    special_minimum, _ = minimum_packing(special_demands, 5)
    assert special_minimum == exhaustive(special_demands, 5) > 2

    checks = []
    for period in PLANTS:
        rng = random.Random(f"W093|rotor-plant|{period}")
        symbols = rng.sample(range(83), 83)
        sites = []
        successor = [None] * 83
        while symbols:
            length = max(length for length in allowed_lengths(period) if length <= len(symbols))
            group, symbols = symbols[:length], symbols[length:]
            for first, following in zip(group, group[1:] + group[:1]):
                successor[first] = following
            for index in sorted(rng.sample(range(length), rng.randint(1, min(length, 3)))):
                sites.append((group, index))
        size = len(sites)
        powers = [list(range(83))]
        for _ in range(period):
            powers.append([successor[label] for label in powers[-1]])
        assert powers[-1] == powers[0]
        packet = []
        for body in range(9):
            origin = 0 if body == 0 else rng.randrange(period)
            source = [(t // period + t % period + 3 * body) % size
                      for t in range(size * period)]
            encoded = []
            for t, token in enumerate(source):
                group, index = sites[token]
                phase = (t + origin) % period
                glyph = group[(index + phase) % len(group)]
                assert glyph == powers[phase][group[index]]
                encoded.append(glyph)
            for t, glyph in enumerate(encoded):
                phase = (t + origin) % period
                recovered = next(token for token, (group, index) in enumerate(sites)
                                 if powers[phase][group[index]] == glyph)
                assert recovered == source[t]
            packet.append(encoded)
        assert set().union(*map(set, packet)) == set(range(83))
        demands = mask_demands(packet, period, 83)
        assert demands == literal_demands(packet, period, 83)
        minimum, _ = minimum_packing(demands, period)
        assert minimum == bottom_up(demands, period) <= size
        checks.append({"period": period, "planted_sites": size, "certified_lower": minimum,
                       "cells": sum(map(len, packet))})
    return {"tiny_packets": 64, "plants": checks, "phase_only_counterexample_bound": special_minimum}


def main():
    start, clock = utc(), time.perf_counter()
    controls = qualification()
    baseline = json.loads((OUT / "eyes.json").read_text())
    packet, inputs = load_eyes()
    assert baseline["inputs_sha256"] == inputs
    rows = []
    for period in PERIODS:
        began = time.process_time()
        demands = mask_demands(packet, period, 83)
        assert demands == literal_demands(packet, period, 83)
        bound, groups = minimum_packing(demands, period)
        assert bound == bottom_up(demands, period)
        seconds = time.process_time() - began
        assert seconds < 3
        rows.append({"period": period, "lower": bound, "groups": groups,
                     "demand_histogram": dict(Counter(demands)),
                     "decisions": {cap: "absent" if bound > cap else "unresolved" for cap in CAPS},
                     "cpu_seconds": seconds})
        print(period, bound, round(seconds, 3), flush=True)
    data = {"inputs_sha256": inputs, "controls": controls, "rows": rows,
            "protocol_sha256": protocol("D"), "script_sha256": sha(Path(__file__).read_bytes())}
    record(OUT / "rotor.json", data, start, clock)


if __name__ == "__main__":
    main()
