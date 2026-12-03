"""Recompute intact-verse plant power after admitting source-memory controls."""

from bisect import bisect_left
from fractions import Fraction
import json
from pathlib import Path
import time

from phase_lag import NOTE, RESULTS, sha, utc
from source_memory import ARMS, OUTPUT as MEMORY, PACKETS
from source_null import EVALUATION, REFERENCE, REFERENCE_COUNT

OUTPUT = RESULTS / "WIDENED_NULL.json"


def fractions(counts):
    return {
        int(d): Fraction(c[0] * c[3] - c[1] * c[2], c[1] * c[3])
        for d, c in counts.items()
    }


def interval(threshold, pools):
    values = {}
    for family, (scores, target) in pools.items():
        below = bisect_left(scores, threshold)
        values[family] = [
            Fraction(1 + len(scores) - below, 1 + target),
            Fraction(1 + target - below, 1 + target),
        ]
    return values, max(x[0] for x in values.values()), max(x[1] for x in values.values())


def main():
    start = utc()
    clock = time.perf_counter()
    note = NOTE.read_text().split("### Follow-up F — Power with the source-memory countermodel admitted\n", 1)[1]
    protocol = note.split("\n## Results\n", 1)[0].split("\n### Follow-up", 1)[0]
    memory_bytes, eval_bytes, ref_bytes = MEMORY.read_bytes(), EVALUATION.read_bytes(), REFERENCE.read_bytes()
    memory, test, reference = json.loads(memory_bytes), json.loads(eval_bytes), json.loads(ref_bytes)
    assert memory["verse_reference_sha256"] == test["reference_sha256"] == sha(ref_bytes)
    pools = {}
    for cell, stats in memory["cells"].items():
        for arm in ARMS:
            samples = sorted(Fraction(row[arm]["maximum"]) for row in stats["rows"]
                             if "maximum" in row.get(arm, {}))
            assert len(samples) == stats["totals"][arm]["complete"]
            pools[f"source memory {cell} {arm}"] = samples, PACKETS
    for cell, stats in reference["cells"].items():
        pools[f"verse {cell}"] = sorted(map(Fraction, stats["maxima"])), REFERENCE_COUNT
    outcomes = {}
    for cell, stats in test["cells"].items():
        period = int(cell.split("/")[0])
        rows = []
        for output in stats["rows"]:
            values = fractions(output["feedback"]["counts"])
            threshold = values[period]
            unique = all(values[d] < threshold for d in values if d != period)
            assert threshold == Fraction(output["feedback"]["threshold"])
            tails, lower, upper = interval(threshold, pools)
            rows.append({
                "number": output["number"], "true_lag_score": str(threshold),
                "correct_unique_rank": unique, "lower_tail": str(lower), "upper_tail": str(upper),
                "possible": unique and lower <= Fraction(1, 20),
                "definite": unique and upper <= Fraction(1, 20),
                "least_favorable": [name for name, pair in tails.items() if pair[1] == upper],
            })
        outcomes[cell] = {
            "possible": sum(r["possible"] for r in rows),
            "definite": sum(r["definite"] for r in rows), "rows": rows,
        }
    totals = {bound: sum(cell[bound] for cell in outcomes.values())
              for bound in ("possible", "definite")}
    result = {
        "start_utc": start, "end_utc": utc(),
        "elapsed_seconds": time.perf_counter() - clock,
        "script_sha256": sha(Path(__file__).read_bytes()), "protocol_sha256": sha(protocol.encode()),
        "source_memory_sha256": sha(memory_bytes), "evaluation_sha256": sha(eval_bytes),
        "verse_reference_sha256": sha(ref_bytes), "cells": outcomes, "totals": totals,
        "power_can_pass": all(row["possible"] >= 9 for row in outcomes.values()),
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"totals": totals, "power_can_pass": result["power_can_pass"]}), flush=True)


if __name__ == "__main__":
    main()
