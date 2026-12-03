"""Capacity controls preserving each eleven-cell block's internal order."""

from collections import Counter
import json
from pathlib import Path
import random
import time

from frontier import protocol
from packed import Lanes, search
from phase import literal_support
from screen import OUT, body_masks, load_eyes, no_doubles, record, sha, utc


COUNT = 99
FIXED = 24
WIDTH = 11
TESTED = (13, 12, 10, 9, 8, 7)


def decompose(body):
    boundary = FIXED + WIDTH * ((len(body) - FIXED) // WIDTH)
    blocks = [tuple(body[start:start + WIDTH]) for start in range(FIXED, boundary, WIDTH)]
    return tuple(body[:FIXED]), blocks, tuple(body[boundary:])


def literal_phase_sets(body):
    return [set(body[start::WIDTH]) for start in range(WIDTH)]


def generate(packet, number):
    rng = random.Random(f"W093|block-null|{number}")
    generated, attempts = [], []
    for body in packet:
        prefix, blocks, end = decompose(body)
        for attempt in range(1, 1025):
            shuffled = list(blocks)
            rng.shuffle(shuffled)
            candidate = prefix + tuple(value for block in shuffled for value in block) + end
            if no_doubles(candidate):
                break
        else:
            return None, attempts
        head_replay, blocks_replay, tail_replay = decompose(candidate)
        assert head_replay == prefix and tail_replay == end
        assert Counter(blocks_replay) == Counter(blocks)
        assert Counter(candidate) == Counter(body)
        assert literal_phase_sets(candidate) == literal_phase_sets(body)
        generated.append(candidate)
        attempts.append(attempt)
    return tuple(generated), attempts


def grade(packet):
    start = time.process_time()
    deadline = start + 4
    cells = {11: {"method": "literal support invariance", "status": "absent"}}
    for period in TESTED:
        if time.process_time() >= deadline:
            break
        masks = body_masks(packet, period)
        lanes = Lanes(period)
        start_route = time.process_time()
        first = search(packet, masks, lanes, 32, min(deadline, start_route + 1.5), False)
        start_route = time.process_time()
        second = search(packet, masks, lanes, 32, min(deadline, start_route + 1.5), True)
        statuses = tuple(route["status"] for route in (first, second))
        cells[period] = {"routes": statuses, "attempts": (first["attempts"], second["attempts"])}
        for route in (first, second):
            if route["status"] == "feasible":
                assert "absent" not in statuses
                support = literal_support(packet, period, route["origins"])
                assert max(support) <= 32
                cells[period]["witness"] = {"origins": route["origins"], "support": support}
                return "feasible", cells, time.process_time() - start
        cells[period]["status"] = "absent" if statuses == ("absent", "absent") else "unknown"
    absent = len(cells) == 7 and all(cell["status"] == "absent" for cell in cells.values())
    return "absent" if absent else "unknown", cells, time.process_time() - start


def main():
    start, clock = utc(), time.perf_counter()
    baseline = json.loads((OUT / "eyes.json").read_text())
    packet, inputs = load_eyes()
    assert baseline["inputs_sha256"] == inputs
    assert all(row["independent"]["32"]["status"] == "absent" for row in baseline["rows"]
               if row["period"] <= 13)
    maximal = [p for p in range(2, 14) if not any(q % p == 0 for q in range(p + 1, 14))]
    assert set(maximal) == set(TESTED).union({11})
    seen = set()
    rows = []
    counts = Counter()
    for number in range(1, COUNT + 1):
        block_packet, attempts = generate(packet, number)
        if block_packet is None:
            rows.append({"number": number, "status": "generation cap", "attempts": attempts})
            counts["generation cap"] += 1
            continue
        digest = sha(b"".join(map(bytes, block_packet)))
        seen.add(digest)
        decision, details, seconds = grade(block_packet)
        counts[decision] += 1
        rows.append({"number": number, "packet_sha256": digest, "status": decision,
                     "generation_attempts": attempts, "cells": details,
                     "cpu_seconds": seconds})
        if number % 20 == 0:
            print(number, dict(counts), flush=True)
    data = {"inputs_sha256": inputs, "maximal_periods": maximal, "cells": rows,
            "counts": dict(counts), "distinct_packets": len(seen),
            "whole_menu_tail_numerators": [1 + counts["absent"], COUNT + 1 - counts["feasible"]],
            "tail_denominator": COUNT + 1, "protocol_sha256": protocol("I"),
            "script_sha256": sha(Path(__file__).read_bytes())}
    record(OUT / "block_null.json", data, start, clock)


if __name__ == "__main__":
    main()
