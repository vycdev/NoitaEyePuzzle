"""Extend the audited block-control packets to the remaining three periods."""

from collections import Counter
import json
from pathlib import Path
import time

from block_null import generate
from frontier import protocol
from packed import Lanes, search
from phase import literal_support
from screen import OUT, body_masks, load_eyes, record, sha, utc


PERIODS = (16, 15, 14)


def grade(packet):
    start = time.process_time()
    deadline = start + 12
    cells = {}
    for period in PERIODS:
        if time.process_time() >= deadline:
            break
        masks = body_masks(packet, period)
        lanes = Lanes(period)
        start_route = time.process_time()
        first = search(packet, masks, lanes, 32, min(deadline, start_route + 2.5), False)
        start_route = time.process_time()
        second = search(packet, masks, lanes, 32, min(deadline, start_route + 2.5), True)
        statuses = tuple(route["status"] for route in (first, second))
        cells[period] = {"routes": statuses, "attempts": (first["attempts"], second["attempts"])}
        for route in (first, second):
            if route["status"] == "feasible":
                assert "absent" not in statuses
                occupancy = literal_support(packet, period, route["origins"])
                assert max(occupancy) <= 32
                cells[period]["witness"] = {"origins": route["origins"], "support": occupancy}
                return "feasible", cells, time.process_time() - start
    absent = len(cells) == 3 and all(cell["routes"] == ("absent", "absent") for cell in cells.values())
    return "absent" if absent else "unknown", cells, time.process_time() - start


def main():
    start, clock = utc(), time.perf_counter()
    earlier = json.loads((OUT / "block_null.json").read_text())
    packet, inputs = load_eyes()
    assert earlier["inputs_sha256"] == inputs and earlier["counts"] == {"absent": 99}
    rows = []
    counts = Counter()
    for previous in earlier["cells"]:
        number = previous["number"]
        null, attempts = generate(packet, number)
        assert null is not None and attempts == previous["generation_attempts"]
        digest = sha(b"".join(map(bytes, null)))
        assert digest == previous["packet_sha256"]
        decision, details, seconds = grade(null)
        counts[decision] += 1
        rows.append({"number": number, "packet_sha256": digest, "status": decision,
                     "cells": details, "cpu_seconds": seconds})
        if number % 20 == 0:
            print(number, dict(counts), flush=True)
    data = {"inputs_sha256": inputs, "cells": rows, "counts": dict(counts),
            "whole_menu_tail_numerators": [1 + counts["absent"], 100 - counts["feasible"]],
            "tail_denominator": 100, "protocol_sha256": protocol("K"),
            "script_sha256": sha(Path(__file__).read_bytes())}
    record(OUT / "block_extension.json", data, start, clock)


if __name__ == "__main__":
    main()
