"""Replay the archived, unmodified mf1956-v1 solver on the two opened practice sets."""
from datetime import datetime
import json
import shutil
import subprocess
import sys

from ft1578_runtime import ROOT, awake, environment, free_disk, read, utc, verify, write, interruptible
import mf1956_run as baseline

OUT = ROOT / "results/cribmove_1959_20261127"
WORK = OUT / "generated"
PARENT = ROOT / "results/movefree_1956_20261127"
REVISION = "2dbc73090"
START_UTC = "2026-11-27T21:43:24+00:00"
PLANTS = ("EN1", "FI1", "EN2", "FI2")
KINDS = ("plant", "W4", "L1249", "shuffle")
REPLAY_FILES = (
    "mf1956_model.py", "mf1956_fixed.py", "mf1956_worker.py", "mf1956_toys.py",
    "ft1578_runtime.py", "cd1917_intake.py", "fm1577_common.py", "ra1941_model.py",
    "sh1723_limit.c",
)


def git_file(path):
    return subprocess.check_output(["git", "show", f"{REVISION}:{path.relative_to(ROOT)}"])


def snapshot(name, **fields):
    start = read(OUT / "START.json")
    result = dict(utc=utc(), awake_seconds=round(awake() - start["start_awake_clock_estimate"], 3),
                  free_bytes=shutil.disk_usage(ROOT).free, **fields)
    write(OUT / f"{name}.json", result)
    print(name, fields.get("status"), result["awake_seconds"], flush=True)
    return result


def stage(name, *, reserve=180, deadline=None):
    start = read(OUT / "START.json")
    end = min(start["awake_deadline"] - reserve, deadline or float("inf"))
    free_disk()
    if awake() >= end:
        raise TimeoutError(f"Awake deadline before {name}")
    snapshot(f"{name}_START", status="RUNNING", deadline_awake=end)
    return end


def paths():
    baseline.WORK = WORK
    baseline.LAUNCHER = WORK / "mf1956_limit"


def main():
    environment(WORK)
    interruptible()
    paths()
    start = awake() - (datetime.fromisoformat(utc()) - datetime.fromisoformat(START_UTC)).total_seconds()
    assert not (OUT / "START.json").exists()
    write(OUT / "START.json", dict(start_utc=START_UTC, start_awake_clock_estimate=start,
                                    awake_deadline=start + 10800, max_workers=2,
                                    intake_awake_deadline=start + 1200,
                                    clock="macOS CLOCK_UPTIME_RAW, paired to the observed UTC start"))
    try:
        end = stage("STAGE0", reserve=0, deadline=start + 1200)
        for file in REPLAY_FILES:
            path = ROOT / "scripts" / file
            assert path.read_bytes() == git_file(path), file
        old = json.loads(git_file(PARENT / "STAGE0.json"))
        saved_inputs = {}
        for tag in PLANTS:
            record = old["plants"][tag]
            for item in [record["answer"], *[record["packets"][kind] for kind in KINDS]]:
                verify(item)
                saved_inputs[item["path"]] = item
        baseline.compile_guard()
        given = [(tag, "plant") for tag in PLANTS[:2]]
        for tag in PLANTS:
            name = f"{tag}-answer.json"
            shutil.copyfile(PARENT / "generated" / name, WORK / name)
        for tag, kind in given:
            name = f"{tag}-{kind}.json"
            shutil.copyfile(PARENT / "generated" / name, WORK / name)
        info, jobs = baseline.jobs("A", given, "count", 300)
        jobs.insert(0, ("memory", ("memory", OUT / "MEMORY.json"), WORK / "memory.log", 30))
        done = baseline.run_batch(jobs, end)
        cases = baseline.grade(info, done, 300)
        for row in cases.values():
            assert row["status"] == "EXHAUSTED" and row["witness_count"] == 1, row
            assert row["correct_characters"] == 1027 and row["reencrypted_messages"] == 9, row
        assert done["memory"]["returncode"] == 0 and read(OUT / "MEMORY.json")["status"] == "PASS"
        assert awake() < end
        snapshot("STAGE0", status="PASS", predecessor=REVISION, verified=saved_inputs,
                 cases=cases, memory=read(OUT / "MEMORY.json"))
    except Exception as error:
        snapshot("STAGE0", status="FAIL", error=repr(error))
        raise


if __name__ == "__main__":
    main()
