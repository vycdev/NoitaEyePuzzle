"""Compare the five primary quartet menus with independent capped minima."""

from math import comb
import subprocess
import sys
import time

from decide48 import cpu
from geometry import (BULK, LENGTHS, MENU, PROJECTION_SECONDS, RESULTS, frame, prior, read_json,
                      write_receipt)


def main():
    begin, wall = cpu(), time.monotonic()
    census = prior.census
    census.BULK = BULK
    source = prior.prior.SOURCE_FILES["census"]
    subprocess.run(["c++", "-O3", "-std=c++17", "-dynamiclib", str(source),
                    "-o", str(BULK / "census.dylib")], check=True)
    routine = census.load()
    control = census.controls(routine, time.process_time() + 35)
    times, _, _, digest = frame()
    ticks = [times[x] for x in sorted(times)]
    partial = len(sys.argv) > 1
    if partial:
        requested = [int(value) for value in sys.argv[1:]]
        if requested != sorted(set(requested)) or any(not 0 <= index < len(MENU) for index in requested):
            raise SystemExit("Pass unique allocation indices in primary order")
        tested = [{"index": index, "ceilings": [10, *MENU[index]]} for index in requested]
    else:
        tested = read_json(RESULTS / "frontier.json")["tested"]
    destination = RESULTS / "quartet_census.json"
    old = read_json(destination) if destination.is_file() else {"frame_sha256": digest, "allocations": []}
    if old["frame_sha256"] != digest:
        raise ValueError("Existing census checkpoints use a different demand frame")
    cached = {row["index"]: row for row in old["allocations"]}
    report = {"frame_sha256": digest, "controls": control, "allocations": []}
    for item in tested:
        cell_begin = cpu()
        index = item["index"]
        saved = read_json(RESULTS / f"split_{index}.json")
        if (saved["frame_sha256"] != digest or saved["ceilings"] != item["ceilings"]
                or "cpu_seconds" not in saved):
            raise ValueError("Primary and independent census scopes disagree or split is still running")
        if index in cached:
            row = cached.pop(index)
            if row["ceilings"] != item["ceilings"]:
                raise ValueError("Saved census uses a different allocation")
            report["allocations"].append(row)
            continue
        allowance = min(25, PROJECTION_SECONDS - saved.get("projection_cpu_seconds",
                                                             saved["cpu_seconds"]))
        row = {"index": index, "ceilings": item["ceilings"], "status": "UNKNOWN", "cells": []}
        if allowance <= 1 or "quartets" not in saved:
            row["reason"] = "No remaining projection census budget or incomplete primary menu"
        else:
            deadline = time.process_time() + allowance - 0.1
            try:
                for length, cap, first in zip(LENGTHS, item["ceilings"][1:],
                                              saved["quartets"]["groups"], strict=True):
                    by_triple, strict, fits = census.scan(routine, ticks, length, cap, cap, deadline)[cap]
                    total = by_triple + strict + fits
                    if (total, by_triple, strict) != (first["examined"], first["redundant_by_triple"],
                                                       first["strict"]) or total != comb(82, 4):
                        raise ValueError("Independent quartet classification count changed")
                    row["cells"].append({"length": length, "ceiling": cap, "quartets": total,
                                          "redundant_by_triple": by_triple, "strict": strict,
                                          "compatible": fits})
                row["status"] = "CHECKED"
            except TimeoutError as error:
                row["reason"] = str(error)
        row["cpu_seconds"] = cpu() - cell_begin
        report["allocations"].append(row)
    if partial:
        report["allocations"] = sorted([*report["allocations"], *cached.values()],
                                       key=lambda row: row["index"])
    report.update(cpu_seconds=cpu() - begin + old.get("cpu_seconds", 0),
                  wall_seconds=time.monotonic() - wall + old.get("wall_seconds", 0),
                  utc=prior.placement.stamp())
    write_receipt("quartet_census", report)


if __name__ == "__main__":
    main()
