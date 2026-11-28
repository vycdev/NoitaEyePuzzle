"""Measure cube splits for the synthetic Separator16 practice solver."""

import argparse
from datetime import datetime
import json
from pathlib import Path
import subprocess
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from sb1982_pilot import grade_branch, plant
from sb1982_run import OUT as PRIOR
from su1981_run import COMPILE, SH, case_paths, command

OUT = ROOT / "results/cubesplit_1984_20261128"
WORK = OUT / "generated"
SOURCE = ROOT / "scripts/cs1984_v1.cpp"
BINARY = WORK / "cs1984-v1"
HARD_SECONDS = 10800
STAGE_SECONDS = {0: 900, 1: 5400, 2: 3600, 3: HARD_SECONDS}
DECKS = ("EN1", "FI1")
CAP = 120


def clock():
    now = awake()
    start = read(OUT / "START.json")
    return dict(utc=utc(), awake_clock=now, free_bytes=free_disk(),
                elapsed_awake=round(now - start["start_awake"], 3) if start else None)


def checkpoint(name, **fields):
    row = fields | {"checkpoint": clock()}
    write(OUT / f"{name}.json", row)
    print(name, fields["status"], row["checkpoint"]["elapsed_awake"], flush=True)
    return row


def begin(stage):
    name = f"STAGE{stage}_START"
    row = read(OUT / f"{name}.json")
    if row is None:
        start = read(OUT / "START.json")["start_awake"]
        origin = start if stage == 0 else awake()
        row = checkpoint(name, status="RUNNING",
                         deadline_awake=min(origin + STAGE_SECONDS[stage], start + HARD_SECONDS))
    check_launch(row["deadline_awake"])
    return row["deadline_awake"]


def check_launch(end):
    free_disk()
    remaining = end - awake()
    if remaining <= 0:
        raise TimeoutError("Awake deadline reached")
    return remaining


def native(args, end, **kwargs):
    return subprocess.run([str(arg) for arg in args], cwd=ROOT, check=True,
                          timeout=check_launch(end), **kwargs)


def intake(start_utc, initial_free_bytes):
    if not (OUT / "START.json").exists():
        origin = awake() - (time.time() - datetime.fromisoformat(start_utc).timestamp())
        write(OUT / "START.json", dict(utc=start_utc, start_awake=origin,
              initial_free_bytes=initial_free_bytes, hard_awake_seconds=HARD_SECONDS, workers=2))
    end = begin(0)
    rows = {}
    try:
        freeze = read(PRIOR / "PILOT_FREEZE.json")
        source = ROOT / verify(freeze["source"])["path"]
        binary = WORK / "sb1982-v1"
        native([*COMPILE, source, "-o", binary], end)
        for tag in ("FI1-s12", "EN1-wrong1-01", "FI1-wrong1-01"):
            group = "LADDER" if tag.endswith("s12") else "PROFILE"
            prior = next(row for row in freeze["cases"] if row["tag"] == tag)
            paths = case_paths(WORK / "intake" / tag)
            for name, spec in prior["pins"].items():
                paths[name] = ROOT / verify(spec)["path"]
            with paths["errors"].open("w") as stream:
                native(command(binary, paths, prior["cap"], end, 1), end, stderr=stream)
            seal = read(PRIOR / f"{group}_SEAL.json")["outputs"][tag]
            verify(seal["keys"], paths["keys"])
            prior_result = read(PRIOR / ("STAGE1.json" if group == "LADDER" else "PROFILE.json"))
            expected = prior_result["cases"][tag]
            truth = None
            if group == "LADDER":
                from sb1982_run import make_packet

                p, answer = plant("FI1")
                _, truth = make_packet(p["ciphertext"], answer["plaintext"], p["n"], p["a"],
                                       16, 24, "pattern")
            result = grade_branch(paths, truth)
            for name in ("status", "nodes", "read"):
                assert result[name] == expected[name], (tag, name, result[name], expected[name])
            rows[tag] = {k: result[k] for k in ("status", "cpu_seconds", "nodes", "best")}
            rows[tag]["witness"] = pin(paths["keys"])
    except Exception as error:
        checkpoint("STAGE0", status="FAIL", cases=rows, error=repr(error))
        raise
    checkpoint("STAGE0", status="PASS", cases=rows, binary=pin(binary),
               archived_binary_match=pin(binary)["sha256"] == freeze["binary"]["sha256"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("intake", "build", "freeze", "pilot", "conquer"))
    parser.add_argument("--start")
    parser.add_argument("--initial-free", type=int)
    args = parser.parse_args()
    environment(WORK / "cache")
    if args.action == "intake":
        intake(args.start, args.initial_free)
    else:
        import cs1984_pilot

        getattr(cs1984_pilot, args.action)()


if __name__ == "__main__":
    main()
