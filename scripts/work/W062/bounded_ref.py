"""Audit exact inclusive tails under every completion of capped reference draws."""

from fractions import Fraction
import json
from pathlib import Path
import time

from phase_lag import ARMS, NOTE, RESULTS, excess, sha, utc
from source_null import EVALUATION, REFERENCE, REFERENCE_COUNT

OUTPUT = RESULTS / "SOURCE_NULL_BOUNDS.json"


def cell_bounds(scores, maxima, plant_lag):
    if "counts" not in scores:
        return None
    values = {int(lag): excess(counts) for lag, counts in scores["counts"].items()}
    top = [lag for lag, value in values.items() if value == max(values.values())]
    threshold = max(values.values()) if plant_lag is None else values[plant_lag]
    assert top == scores["top_lags"] and threshold == Fraction(scores["threshold"])
    counts = {}
    for cell, pool in maxima.items():
        below = sum(value < threshold for value in pool)
        lower = len(pool) - below
        upper = REFERENCE_COUNT - below
        counts[cell] = lower, upper
    composite = tuple(map(max, zip(*counts.values())))
    correct = plant_lag is None or top == [plant_lag]
    return {
        "tail_exceedances_by_cell": counts,
        "composite_p_interval": [(1 + tail) / (1 + REFERENCE_COUNT) for tail in composite],
        "definite": correct and composite[1] <= 9,
        "possible": correct and composite[0] <= 9,
    }


def main():
    start = utc()
    clock = time.perf_counter()
    section = NOTE.read_text().split("### Follow-up B — Bounds for a capped reference draw\n", 1)[1]
    section = section.split("\n## Results\n", 1)[0].split("\n### Follow-up", 1)[0]
    ref_bytes, eval_bytes = REFERENCE.read_bytes(), EVALUATION.read_bytes()
    reference, evaluation = json.loads(ref_bytes), json.loads(eval_bytes)
    assert evaluation["reference_sha256"] == sha(ref_bytes)
    maxima = {
        cell: list(map(Fraction, data["maxima"])) for cell, data in reference["cells"].items()
    }
    cells = {}
    incomplete = False
    for cell, data in evaluation["cells"].items():
        period = int(cell.split("/")[0])
        outcome = {arm: {"definite": 0, "possible": 0} for arm in ARMS}
        packet_rows = []
        for row in data["rows"]:
            packet = {"number": row["number"]}
            for arm in ARMS:
                bound = cell_bounds(row[arm], maxima, period if arm == "feedback" else None)
                packet[arm] = bound
                if bound is None:
                    incomplete = True
                    continue
                for status in ("definite", "possible"):
                    outcome[arm][status] += bound[status]
            packet_rows.append(packet)
        cells[cell] = {"outcome": outcome, "packets": packet_rows}
    totals = {
        arm: {status: sum(cell["outcome"][arm][status] for cell in cells.values())
              for status in ("definite", "possible")}
        for arm in ARMS
    }
    robust_pass = totals["phase"]["possible"] <= 5 and all(
        cell["outcome"]["feedback"]["definite"] >= 9 and cell["outcome"]["phase"]["possible"] <= 1
        for cell in cells.values()
    )
    robust_fail = totals["phase"]["definite"] > 5 or any(
        cell["outcome"]["feedback"]["possible"] < 9 or cell["outcome"]["phase"]["definite"] > 1
        for cell in cells.values()
    )
    decision = "passed" if not incomplete and robust_pass else (
        "failed" if not incomplete and robust_fail else "incomplete"
    )
    result = {
        "start_utc": start, "end_utc": utc(),
        "elapsed_seconds": time.perf_counter() - clock,
        "protocol_sha256": sha(section.encode()),
        "script_sha256": sha(Path(__file__).read_bytes()),
        "reference_sha256": sha(ref_bytes), "evaluation_sha256": sha(eval_bytes),
        "reference_missing": {cell: REFERENCE_COUNT - len(pool) for cell, pool in maxima.items()},
        "qualification": decision, "totals": totals, "cells": cells,
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("reference_missing", "qualification", "totals")}),
          flush=True)


if __name__ == "__main__":
    main()
