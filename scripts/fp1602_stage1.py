"""Measure the unchanged prefix worker on the four pinned comparison inputs."""
from pathlib import Path

import pysolvers

from cf1583_worker import prefix_packet
from fm1577_common import awake, read, replay, write
from fp1602_runtime import OUT, WORK, checkpoint, pin, timed

TAGS = ("1577-fi-1027", "1577-fi-960", "1577-fi-899", "dev-fi-899")


def stage1():
    stage0 = read(OUT / "STAGE0.json")
    assert stage0["status"] == "PASS"
    end = awake()+2700
    checkpoint("STAGE1_START", status="RUNNING", cap_seconds=2700, native=pin(Path(pysolvers.__file__)))
    rows = []
    for tag in TAGS:
        packet = prefix_packet(read(WORK / "inputs" / f"{tag}.json"))
        path = WORK / "inputs" / f"{tag}-prefix.json"
        write(path, packet)
        row, raw = timed(f"baseline-{tag}", 600, lambda output, stop: (
            "fp1602_baseline.py", path, output, stop, WORK / "cache/learned.dylib"),
            alloc=True, stage_end=end)
        if raw:
            assert raw["initial_cnf"] == stage0["formulas"][tag]["initial"], tag
        if row["status"] == "SAT":
            assert replay(packet, raw["certificate"], "W4") == 9
        row["measurements"] = {key: raw.get(key) for key in ("initial_cnf", "build_seconds", "samples", "sat")}
        rows.append(dict(tag=tag, **row))
        checkpoint("STAGE1_PROGRESS", status="RUNNING", rows=rows)
    checkpoint("STAGE1", status="COMPLETE" if all(r["reaped"] for r in rows if "reaped" in r) and
               all("reaped" in r for r in rows) else "INCOMPLETE", rows=rows)


if __name__ == "__main__":
    stage1()
