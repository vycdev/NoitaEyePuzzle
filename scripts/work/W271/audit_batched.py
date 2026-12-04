"""Census each long cycle once through all five support thresholds."""

from math import comb
import time

from decide48 import cpu
from geometry import BULK, CELL_SECONDS, LENGTHS, RESULTS, frame, prior, read_json, write_receipt


def main():
    before, wall = cpu(), time.monotonic()
    report = read_json(RESULTS / "frontier.json")
    original_census = read_json(RESULTS / "quartet_census.json")
    marginal = read_json(RESULTS / "marginal_frontier.json")
    continued = read_json(RESULTS / "resumed_anchors.json")
    continuation_cpu = {row["index"]: row["cpu_seconds"] for row in continued["tested"]}
    times, _, _, digest = frame()
    if any(receipt["frame_sha256"] != digest
           for receipt in (report, original_census, marginal, continued)):
        raise ValueError("Shared quartet census uses another demand frame")
    ticks = [times[label] for label in sorted(times)]
    census = prior.census
    census.BULK = BULK
    routine = census.load()
    deadline = time.process_time() + 74 - (cpu() - before)
    counts, records = {}, []
    marginal_spent = {row["index"]: row["projection_cpu_seconds_through_marginal"]
                      for row in marginal["tested"]}
    census_spent = {row["index"]: row["cpu_seconds"] for row in original_census["allocations"]}
    for period in LENGTHS:
        try:
            candidates = census.scan(routine, ticks, period, 17, 21, deadline)
        except TimeoutError:
            break
        compatible = [value[2] for value in candidates.values()]
        if compatible != sorted(compatible) or any(sum(value) != comb(82, 4)
                                                   for value in candidates.values()):
            raise ValueError("Independent threshold counts are incomplete or nonmonotone")
        counts[period] = candidates
    charge = (cpu() - before) / len(report["tested"])
    for split in report["tested"]:
        index = split["index"]
        primary = read_json(RESULTS / f"split_{index}.json")
        if "quartets" not in primary:
            continue
        base_cpu = (primary["cpu_seconds"] + marginal_spent[index]
                    - primary.get("projection_cpu_seconds", primary["cpu_seconds"])
                    if index in marginal_spent
                    else primary["cpu_seconds"] + census_spent[index])
        if base_cpu + continuation_cpu.get(index, 0) + charge > CELL_SECONDS:
            continue
        for period, ceiling, original in zip(LENGTHS, split["ceilings"][1:],
                                              primary["quartets"]["groups"], strict=True):
            if period not in counts:
                continue
            redundant, strict, compatible = counts[period][ceiling]
            if (redundant, strict, redundant + strict + compatible) != (
                    original["redundant_by_triple"], original["strict"], original["examined"]):
                raise ValueError("Shared independent quartet census changed a primary cell")
            records.append({"index": index, "period": period, "ceiling": ceiling,
                            "redundant_by_triple": redundant, "strict": strict,
                            "compatible": compatible})
    total = cpu() - before
    if total > 75:
        raise TimeoutError("Shared quartet census exceeded its declared cap")
    write_receipt("batched_census", {
        "frame_sha256": digest, "counts_by_period": counts, "cells": records,
        "shared_charge_per_allocation": total / len(report["tested"]), "cpu_seconds": total,
        "wall_seconds": time.monotonic() - wall, "utc": prior.placement.stamp(),
    })


if __name__ == "__main__":
    main()
