"""Verify the named practice packets and replay the archived labelled model."""
from datetime import datetime
import json
import shutil
import subprocess
import sys

import cm1959_run as prior
import mf1956_run as baseline
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write

OUT = ROOT / "results/joincrib_1962_20261127"
WORK = OUT / "generated"
REVISION = "e7eb1a621"
START_UTC = "2026-11-27T22:26:41+00:00"
PRIOR = prior.OUT


def checkpoint(label, **fields):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_seconds=round(awake() - start["start_awake"], 3),
               free_bytes=shutil.disk_usage(ROOT).free, **fields)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status"), row["awake_seconds"], flush=True)
    return row


def stage(label, deadline=None, reserve=180):
    free_disk()
    stop = read(OUT / "START.json")["awake_deadline"] - reserve
    if deadline is not None:
        stop = min(stop, deadline)
    if awake() >= stop:
        raise TimeoutError(f"No awake time remains for {label}")
    checkpoint(f"{label}_START", status="RUNNING", deadline_awake=stop)
    return stop


def setup():
    environment(WORK)
    interruptible()
    baseline.WORK = WORK
    baseline.LAUNCHER = WORK / "mf1956_limit"


def archived(path):
    return subprocess.check_output(
        ["git", "show", f"{REVISION}:{path.relative_to(ROOT)}"], cwd=ROOT, timeout=30)


def prior_pin(k, tag, kind, saved):
    name = PRIOR / "generated" / f"K{k:02}" / f"{tag}-{kind}" / "input.json"
    return saved["practice_inputs"][str(name.relative_to(ROOT))]


def intake():
    assert not (OUT / "START.json").exists()
    secondary_clock = datetime.fromisoformat(utc())
    start = awake() - (secondary_clock - datetime.fromisoformat(START_UTC)).total_seconds()
    write(OUT / "START.json", dict(start_utc=START_UTC, start_awake=start,
                                  awake_deadline=start + 12600, intake_deadline=start + 1200,
                                  clock="macOS CLOCK_UPTIME_RAW paired with observed UTC start",
                                  workers=2))
    try:
        end = stage("STAGE0", start + 1200)
        old_freeze = json.loads(archived(prior.FREEZE))
        for item in old_freeze["source"]:
            path = ROOT / item["path"]
            verify(item)
            assert path.read_bytes() == archived(path), path.name
        opened = json.loads(archived(prior.PARENT / "STAGE0.json"))["plants"]
        for tag in (*prior.PILOT, *prior.DONORS.values()):
            row = opened[tag]
            verify(row["answer"])
            if tag in prior.PILOT:
                for kind in ("plant", "W4", "L1249", "shuffle"):
                    verify(row["packets"][kind])
        verified = {}
        for k in (12, 24, 48):
            for tag in prior.PILOT:
                for kind in ("plant", *prior.CONTROLS):
                    directory = WORK / "verified" / f"K{k:02}" / f"{tag}-{kind}"
                    path = prior.make_case(directory, tag, kind, k)
                    verified[f"{k}/{tag}/{kind}"] = verify(prior_pin(k, tag, kind, old_freeze), path)
        baseline.compile_guard()
        location = WORK / "intake-replay"
        location.mkdir()
        packet = location / "input.json"
        shutil.copyfile(WORK / "verified/K48/EN1-plant/input.json", packet)
        cap = old_freeze["budget_cpu_seconds"]
        done = prior.run_batch([prior.spec("EN1", packet, "first", cap)], end)
        replay = prior.result(packet, done["EN1"], cap)
        prior.score(replay, "EN1", prior.PARENT_INPUTS, True)
        assert replay["status"] == "KEY" and replay["read"] and replay["reencrypted_messages"] == 9
        assert awake() < end
        checkpoint("STAGE0", status="PASS", revision=REVISION, verified=verified, replay=replay,
                   source_count=len(old_freeze["source"]), launcher=pin(baseline.LAUNCHER))
    except Exception as error:
        checkpoint("STAGE0", status="FAIL", error=repr(error))
        raise


if __name__ == "__main__":
    setup()
    intake()
