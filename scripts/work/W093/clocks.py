"""Enumerate stricter one-book origin rules for the longer-period frontier."""

from itertools import product
import json
from pathlib import Path
import random
import time

from frontier import counts_of, protocol
from phase import literal_support
from screen import OUT, body_masks, load_eyes, record, sha, utc


PERIODS = range(17, 33)
CAPS = (26, 30, 32)
LAWS = ("direction", "carry_body", "carry_frame")


def carried(lengths, period, framing):
    origins = []
    cursor = 0
    for length in lengths:
        origins.append(cursor % period)
        cursor += length + framing
    return tuple(origins)


def candidates(lengths, period, law):
    if law == "direction":
        return [tuple(shift * (body % 2) for body in range(len(lengths))) for shift in range(period)]
    return [carried(lengths, period, int(law == "carry_frame"))]


def policy(packet, period, law, deadline):
    masks = body_masks(packet, period)
    lengths = tuple(map(len, packet))
    proposals = candidates(lengths, period, law)
    observations = []
    for origins in proposals:
        if time.process_time() >= deadline:
            break
        counts = counts_of(masks, origins)
        assert counts == literal_support(packet, period, origins)
        observations.append({"origins": origins, "support": counts, "maximum": max(counts)})
    complete = len(observations) == len(proposals)
    selected = min(observations, key=lambda row: row["maximum"], default=None)
    decisions = {}
    for cap in CAPS:
        if selected and selected["maximum"] <= cap:
            decisions[cap] = "feasible"
        else:
            decisions[cap] = "absent" if complete else "unknown"
    return {"complete": complete, "trials": observations, "selected": selected, "decisions": decisions}


def controls():
    checked = []
    for period, law in product((17, 23, 31), LAWS):
        rng = random.Random(f"W093|clock-policy|{period}|{law}")
        lengths = [rng.randrange(97, 137) for _ in range(9)]
        options = candidates(lengths, period, law)
        origins = options[rng.randrange(1, period)] if law == "direction" else options[0]
        if law != "direction":
            blocks = []
            for index, length in enumerate(lengths):
                blocks.extend([index] * length)
                if law == "carry_frame":
                    blocks.append(-1)
            assert origins == tuple(blocks.index(body) % period for body in range(9))
        alphabet = 26
        charts = [rng.sample(range(83), alphabet) for _ in range(period)]
        plaintext = [[rng.randrange(alphabet) for _ in range(length)] for length in lengths]
        packet = []
        for body, origin in zip(plaintext, origins):
            encoded = tuple(charts[(origin + position) % period][letter]
                            for position, letter in enumerate(body))
            assert [charts[(origin + position) % period].index(glyph)
                    for position, glyph in enumerate(encoded)] == body
            packet.append(encoded)
        assert max(literal_support(packet, period, origins)) <= alphabet
        result = policy(packet, period, law, float("inf"))
        assert result["decisions"][26] == "feasible"
        checked.append({"period": period, "law": law, "origins": origins})
    return checked


def main():
    start, clock = utc(), time.perf_counter()
    calibrated = controls()
    packed = json.loads((OUT / "packed.json").read_text())
    packet, inputs = load_eyes()
    assert packed["inputs_sha256"] == inputs
    ancestry = {row["period"]: row["combined_cpu_seconds"] for row in packed["rows"]}
    rows = []
    for period in PERIODS:
        started = time.process_time()
        deadline = started + 89.9 - ancestry[period]
        cells = {law: policy(packet, period, law, deadline) for law in LAWS}
        elapsed = time.process_time() - started
        assert ancestry[period] + elapsed < 90
        rows.append({"period": period, "cells": cells, "cpu_seconds": elapsed,
                     "combined_cpu_seconds": ancestry[period] + elapsed})
        print(period, {law: cell["selected"]["maximum"] if cell["selected"] else None
                       for law, cell in cells.items()}, flush=True)
    data = {"inputs_sha256": inputs, "controls": calibrated, "rows": rows,
            "script_sha256": sha(Path(__file__).read_bytes()), "protocol_sha256": protocol("M")}
    record(OUT / "clocks.json", data, start, clock)


if __name__ == "__main__":
    main()
