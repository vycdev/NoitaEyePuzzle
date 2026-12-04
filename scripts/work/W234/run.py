"""Run qualification, paired controls and two independent Eye routes for W234."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import time

from rotor import Packed, census, counts, describe, grade_common
from plants import ALPHABET, ARMS, FORCED_MIDDLES, LENGTHS, PERIOD, plant, tiny
from literal import physical_bodies
from roles import load_eyes

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W234"
NOTE = ROOT / "notes/work/WORK_W234.md"
ALLOCATIONS = {"qualification": 180, "plants": 360, "eyes": 450, "replay": 510}


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pins():
    protocol = NOTE.read_text().split("## Test as fixed before running")[1].split("## What was run")[0]
    names = (
        "scripts/work/W234/run.py", "scripts/work/W234/rotor.py", "scripts/work/W234/plants.py",
        "scripts/work/W136/search.py", "scripts/work/W136/roles.py", "scripts/work/W136/literal.py",
        "scripts/work/W136/controls.py", "scripts/work/W093/packed.py", "scripts/work/W093/rotor.py",
        "scripts/work/W093/screen.py", "scripts/work/W086/replay.py", "scripts/corpus.py",
    )
    return {"protocol_sha256": sha(protocol.strip().encode()),
            "scripts_sha256": {name: sha((ROOT / name).read_bytes()) for name in names}}


def read(stage):
    return json.loads((OUT / f"{stage}.json").read_text())


def pair_record(result):
    if "pairs" not in result:
        return
    result["pair_counts"] = counts(result["pairs"])
    # Hexadecimal masks retain every pair decision without storing 83 offsets as a list.
    for row in result["pairs"]:
        row["passed"] = hex(sum(1 << offset for offset in row["passed"]))


def plants(deadline):
    records = []
    for number in range(1, 13):
        for kind in ("rotor", "padded"):
            if time.process_time() >= deadline:
                return {"rows": records, "status": "capped"}
            packet, origins, arm, verified, degrees = plant(kind, number)
            offsets = ARMS[arm]
            engine = Packed(packet, PERIOD, ALPHABET, offsets)
            filled = 0
            for body, origin in zip(engine.tables, origins):
                filled |= body[origin]
            truth = describe(packet, PERIOD, ALPHABET, offsets, origins)
            assert truth["grade"] == engine.check(filled) == "passes"
            assert all(len(truth["overlaps"].get(q, [])) == arm
                       for middle in FORCED_MIDDLES for q in ((middle - 1) % PERIOD, middle))
            result = census(packet, PERIOD, ALPHABET, offsets,
                            min(time.process_time() + 10, deadline))
            for witness in result["tree"]["survivors"]:
                assert describe(packet, PERIOD, ALPHABET, offsets, witness)["grade"] == "passes"
            result.pop("pairs", None)
            records.append({
                "kind": kind, "number": number, "arm": arm, "true_origins": origins,
                "true_overlap_boundaries": len(truth["overlaps"]),
                "true_forced_glyphs": len(truth["domains"]),
                "checked_ordered_pairs": verified, "verified_cells": sum(map(len, packet)),
                "chart_successor_degrees": degrees, "packet_sha256": sha(b"".join(map(bytes, packet))),
                **result,
            })
            print(kind, number, arm, result["tree"]["status"],
                  round(result["cpu_seconds"], 3), flush=True)
    return {"rows": records, "status": "complete"}


def eyes(deadline, replay):
    packet, input_hashes = load_eyes()
    if replay:
        independently_read = physical_bodies()
        assert independently_read == packet
        packet = independently_read
    assert tuple(map(len, packet)) == LENGTHS
    result = {"inputs_sha256": input_hashes, "cells": sum(LENGTHS), "identity_overlap": ALPHABET,
              "rows": []}
    earlier = read("eyes")["rows"] if replay else None
    for arm, offsets in enumerate(ARMS):
        allotment = (deadline - time.process_time()) / (len(ARMS) - arm)
        screened = census(packet, PERIOD, ALPHABET, offsets,
                          min(time.process_time() + allotment, deadline), replay=replay)
        screened["common_detail"] = describe(packet, PERIOD, ALPHABET, offsets, (0,) * len(packet))
        assert screened["common"] == screened["common_detail"]["grade"]
        screened["survivor_detail"] = [
            describe(packet, PERIOD, ALPHABET, offsets, row)
            for row in screened["tree"]["survivors"]
        ]
        assert all(witness["grade"] == "passes" for witness in screened["survivor_detail"])
        pair_record(screened)
        if earlier is not None:
            assert earlier[arm]["common_detail"] == json.loads(json.dumps(screened["common_detail"]))
            if "pairs" in earlier[arm] and "pairs" in screened:
                assert earlier[arm]["pairs"] == screened["pairs"]
            if screened["tree"]["status"] == "exhausted":
                assert not earlier[arm]["tree"]["survivors"]
            if earlier[arm]["tree"]["status"] == "exhausted":
                assert not screened["tree"]["survivors"]
        result["rows"].append(screened)
        print(arm, screened.get("pair_counts"), screened["tree"]["status"],
              round(screened["cpu_seconds"], 3), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=ALLOCATIONS)
    stage = parser.parse_args().stage
    path = OUT / f"{stage}.json"
    assert not path.exists(), path
    if stage != "qualification":
        assert read("qualification")["pins"] == pins()
    if stage in ("eyes", "replay"):
        assert read("plants")["status"] == "complete"
    began, wall, started = time.process_time(), time.monotonic(), utc()
    deadline = began + ALLOCATIONS[stage]
    if stage == "qualification":
        data = {"tiny": tiny(deadline)}
    elif stage == "plants":
        data = plants(deadline)
    else:
        data = eyes(deadline, replay=stage == "replay")
    data.update(pins=pins(), start_utc=started, end_utc=utc(),
                cpu_seconds=time.process_time() - began, elapsed_seconds=time.monotonic() - wall)
    blob = json.dumps(data, sort_keys=True, indent=2) + "\n"
    assert len(blob.encode()) < 2**20
    path.write_text(blob)
    print(path.relative_to(ROOT), data["start_utc"], data["end_utc"],
          round(data["cpu_seconds"], 3), flush=True)


if __name__ == "__main__":
    main()
