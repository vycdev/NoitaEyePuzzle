"""Compare bank minima against a histogram null with the opening fixed."""

import json
import random
from bisect import bisect_left, bisect_right
from itertools import combinations
from time import perf_counter, process_time

from run import RESULTS, analyse, digest, load_eyes, save, shuffle_packet, utc

OPENING = 25
SEED = 20261203429
DRAWS = 199


def opening_depths(packet):
    depths = []
    for a, b in combinations(packet, 2):
        depth = 0
        for u, v in zip(a, b):
            if u != v:
                break
            depth += 1
        depths.append(depth)
    return depths


def rank_test(packets):
    keys = sorted(packets[0])
    n = len(packets)
    columns = {key: sorted(packet[key]["minimum"] for packet in packets) for key in keys}
    ranks = []
    for packet in packets:
        tails = {}
        for key in keys:
            value = packet[key]["minimum"]
            values = columns[key]
            lower = bisect_right(values, value)
            upper = n - bisect_left(values, value)
            tails[key] = {"inclusive_lower": lower, "inclusive_upper": upper}
            assert lower == sum(other[key]["minimum"] <= value for other in packets)
            assert upper == sum(other[key]["minimum"] >= value for other in packets)
        ranks.append(tails)
    scores = [min(count for tails in rank.values() for count in tails.values()) for rank in ranks]
    return {"ranks": ranks[0], "adjusted_numerator": sum(x <= scores[0] for x in scores),
            "denominator": n}


def main():
    cpu, wall, start = process_time(), perf_counter(), utc()
    packet, _ = load_eyes()
    eye = json.loads((RESULTS / "eye_certificates.json").read_text(encoding="utf-8"))
    measured = analyse(packet, cpu + 900)
    assert all(eye[key]["minimum"] == row["minimum"] for key, row in measured.items())
    depths = opening_depths(packet)
    assert max(depths) < OPENING
    rng = random.Random(SEED)
    rows = []
    for _ in range(DRAWS):
        control, attempts = shuffle_packet(packet, rng, OPENING)
        assert all(a[:OPENING] == b[:OPENING] and a[-1] == b[-1] for a, b in zip(packet, control))
        assert opening_depths(control) == depths
        rows.append({"sha256": digest(control), "is_identity": control == packet, "attempts": attempts,
                     "cells": analyse(control, cpu + 900)})
    test = rank_test([eye, *(row["cells"] for row in rows)])
    result = {"seed": SEED, "protected_prefix_length": OPENING, "opening_depths": depths,
              "rank_test": test, "controls": rows, "utc_start": start, "utc_end": utc(),
              "wall_seconds": perf_counter() - wall, "process_seconds": process_time() - cpu}
    save("opening_control.json", result)
    print(test)


if __name__ == "__main__":
    main()
