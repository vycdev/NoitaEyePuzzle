"""Estimate how often the full short-period exclusion occurs under a matched shuffle."""

from collections import Counter
import json
from pathlib import Path
import random
import time

from frontier import protocol
from packed import Lanes, search
from phase import literal_support
from screen import OUT, body_masks, load_eyes, no_doubles, record, sha, utc


COUNT = 199
FIXED = 24
PERIODS = range(16, 8, -1)


def generate(packet, number):
    rng = random.Random(f"W093|no-double-null|{number}")
    generated = []
    attempts = []
    for body in packet:
        prefix = tuple(body[:FIXED])
        suffix = list(body[FIXED:])
        for attempt in range(1, 1025):
            shuffled = list(suffix)
            rng.shuffle(shuffled)
            proposal = prefix + tuple(shuffled)
            if no_doubles(proposal):
                generated.append(proposal)
                attempts.append(attempt)
                break
        else:
            return None, attempts
    return tuple(generated), attempts


def audit(packet, generated):
    for body, null in zip(packet, generated):
        assert len(body) == len(null) and Counter(body) == Counter(null)
        assert tuple(body[:FIXED]) == null[:FIXED]
        assert no_doubles(null)
        assert sorted(body) == sorted(null)
        assert all(null[t] != null[t - 1] for t in range(1, len(null)))


def independent_generation(packet, number):
    rng = random.Random(f"W093|no-double-null|{number}")
    bodies = []
    for body in packet:
        for _ in range(1024):
            order = list(range(FIXED, len(body)))
            rng.shuffle(order)
            candidate = tuple(body[index] for index in (*range(FIXED), *order))
            doubles = sum(candidate[index] == candidate[index - 1]
                          for index in range(1, len(candidate)))
            if doubles == 0:
                bodies.append(candidate)
                break
        else:
            return None
    return tuple(bodies)


def grade(packet):
    started = time.process_time()
    deadline = started + 3
    cells = {}
    for period in PERIODS:
        if time.process_time() >= deadline:
            break
        masks = body_masks(packet, period)
        lanes = Lanes(period)
        start = time.process_time()
        first = search(packet, masks, lanes, 32, min(deadline, start + 0.75), False)
        start = time.process_time()
        second = search(packet, masks, lanes, 32, min(deadline, start + 0.75), True)
        cells[period] = {
            "routes": (first["status"], second["status"]),
            "attempts": (first["attempts"], second["attempts"]),
        }
        for route in (first, second):
            if route["status"] == "feasible":
                assert all(check["status"] != "absent" for check in (first, second))
                support = literal_support(packet, period, route["origins"])
                assert max(support) <= 32
                cells[period]["witness"] = {"origins": route["origins"], "support": support}
                return "feasible", cells, time.process_time() - started
    complete = len(cells) == len(PERIODS)
    absent = complete and all(value["routes"] == ("absent", "absent") for value in cells.values())
    return "absent" if absent else "unknown", cells, time.process_time() - started


def main():
    start, clock = utc(), time.perf_counter()
    baseline = json.loads((OUT / "eyes.json").read_text())
    packet, inputs = load_eyes()
    assert baseline["inputs_sha256"] == inputs
    assert all(row["independent"]["32"]["status"] == "absent" for row in baseline["rows"])
    maximal_periods = [p for p in range(2, 17) if not any(q % p == 0 for q in range(p + 1, 17))]
    assert set(maximal_periods) == set(PERIODS)
    rows = []
    counts = Counter()
    seen = set()
    for number in range(1, COUNT + 1):
        generated, attempts = generate(packet, number)
        independent = number % 25 in (1, 2)
        if independent:
            assert independent_generation(packet, number) == generated
        if generated is None:
            rows.append({"number": number, "status": "generation cap", "attempts": attempts})
            counts["generation cap"] += 1
            continue
        audit(packet, generated)
        digest = sha(b"".join(map(bytes, generated)))
        seen.add(digest)
        decision, details, seconds = grade(generated)
        counts[decision] += 1
        rows.append({"number": number, "packet_sha256": digest, "status": decision,
                     "generation_attempts": attempts, "cells": details,
                     "cpu_seconds": seconds, "seed_replayed": independent})
        if number % 20 == 0:
            print(number, dict(counts), flush=True)
    lower = COUNT + 1 - (counts["feasible"] + counts["unknown"] + counts["generation cap"])
    upper = COUNT + 1 - counts["feasible"]
    assert lower == 1 + counts["absent"]
    data = {"inputs_sha256": inputs, "maximal_periods": maximal_periods, "cells": rows,
            "counts": dict(counts), "distinct_packets": len(seen),
            "whole_menu_tail_numerators": [lower, upper], "tail_denominator": COUNT + 1,
            "protocol_sha256": protocol("G"), "script_sha256": sha(Path(__file__).read_bytes())}
    record(OUT / "matched_null.json", data, start, clock)


if __name__ == "__main__":
    main()
