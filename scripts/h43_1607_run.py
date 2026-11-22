"""Run the frozen step 1606 decoder on opened Finnish practice messages."""

import argparse
from contextlib import suppress
from datetime import datetime
from functools import partial
from pathlib import Path
import shutil
from time import sleep

from ft1578_runtime import Child, interruptible
from nj1606_common import (DECK, OUT as PRIOR, ROOT, awake, launch_resources, pin,
                           read, resources, setup, utc, verify, write)
from nj1606_job import child_for, classify, kill_owned
from nj1606_prepare import unit

OUT = ROOT / "results/hidden43fi_1607_20261122"
WORK = ROOT / "generated/h43_1607"
CAP = 4 * 3600
CLOSEOUT = 180


def checkpoint(name, **details):
    start = read(OUT / "START.json")
    elapsed = round(awake() - start["start_awake"], 3)
    write(OUT / f"{name}.json", dict(utc=utc(), awake_seconds=elapsed,
                                    remaining_awake_seconds=round(CAP-elapsed, 3), **details))
    print(name, details.get("status"), elapsed, flush=True)


def before(stage, limit):
    started = awake()
    deadline = min(started + limit, read(OUT / "START.json")["start_awake"] + CAP - CLOSEOUT)
    if deadline <= started:
        raise TimeoutError("Hard awake cap reached before stage launch")
    checkpoint(f"STAGE{stage}_START", status="RUNNING", deadline_awake=deadline)
    return deadline


def capacity(deadline):
    while awake() < deadline:
        try:
            return launch_resources()
        except OSError as error:
            checkpoint("CAPACITY_WAIT", status="WAITING", reason=str(error))
            sleep(max(0, min(15, deadline-awake())))
    raise TimeoutError("Launch capacity did not clear before the awake deadline")


def reap(child, output=None):
    child.proc.kill = partial(kill_owned, child.proc.pid)
    heartbeat = 0
    try:
        while (timing := child.poll("threads" if child.peak_threads > 1 else None)) is None:
            if awake() >= heartbeat:
                raw = read(output) if output is not None else None
                raw = raw or {}
                checkpoint("PROGRESS", status="RUNNING", unit=child.log.stem,
                           run_awake_seconds=round(child.elapsed, 3),
                           cpu_seconds=child.cpu, peak_rss_bytes=child.peak,
                           conflicts=raw.get("sat", {}).get("conflicts"),
                           certificates=len(raw.get("certificates", [])))
                heartbeat = awake() + 60
            sleep(.2)
        return timing
    finally:
        if child.result is None:
            child.poll("interrupted")


def run(unit_spec, inputs, selection, deadline, label=None):
    label = label or unit_spec["id"]
    capacity(deadline)
    cap = min(unit_spec["cap"], deadline-awake())
    if cap < 2:
        raise TimeoutError("Less than two awake seconds available for this run")
    output = WORK / f"{label}.json"
    assert not output.exists()
    child, sample = child_for(unit_spec, inputs, output, cap, None)
    timing = reap(child, output)
    raw = read(output) or {}
    try:
        result = classify(unit_spec, raw, timing, inputs, selection)
        if unit_spec["kind"] == "null" and result.get("candidates"):
            from nj1606_common import replay
            from sc1409_replay_io import text_hash

            packet = read(ROOT / verify(inputs["packet"])["path"])
            for candidate in result["candidates"]:
                key = candidate["witness"]
                replay(packet, key, "L1249")
                assert text_hash(key["plaintext"]) == candidate["text_sha256"]
            result.update(outcome="NULL-ALARM", reason="Matched shuffle replayed a legal ending")
    except (AssertionError, IndexError, KeyError, TypeError, ValueError) as error:
        result = dict(outcome="UNSOUND", timing=timing, reason=repr(error))
    certificates = result.pop("candidates", [])
    result.update(snapshot=pin(output) if output.exists() else None, log=pin(child.log),
                  first_certificate_awake_seconds=certificates[0]["awake_seconds"] if certificates else None,
                  launch_resources=sample, input_pins=inputs, frozen_unit=unit_spec,
                  last_solver_snapshot_awake_seconds=raw.get("elapsed"))
    checkpoint(f"RUN_{label}", status=result["outcome"], **result)
    return result


def start(start_utc):
    assert not (OUT / "START.json").exists()
    current = utc()
    setup(WORK / "tmp")
    write(OUT / "START.json", dict(start_utc=start_utc, recorded_utc=current,
          start_awake=awake()-(datetime.fromisoformat(current) -
                              datetime.fromisoformat(start_utc)).total_seconds(),
          hard_awake_seconds=CAP, **resources()))


def control():
    deadline = before(0, 900)
    job = read(PRIOR / "JOB.json")
    scripts = sorted((ROOT / "scripts").glob("nj1606_*.py"))
    frozen = [pin(path) for path in [*scripts, PRIOR / "JOB.json"]]
    deps = [verify(spec) for spec in job["source_pins"]]
    checkpoint("FROZEN_1606", status="PINNED", sources=frozen, dependencies=deps)
    label = "l1249-29-en-960"
    inputs = job["inputs"][label]
    for spec in inputs.values():
        verify(spec)
    spec = next(row for schedule in job["sanity_schedule"] for row in schedule if row["id"] == label)
    result = run(spec, inputs, job, deadline, "29-en-960")
    assert result["outcome"] == "CERTIFIED" and result["grade"]["correct"] == 1027, result["outcome"]
    assert result["grade"]["hidden_correct"] == 67 and result["grade"]["messages"] == 9


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("control",))
    parser.add_argument("--start-utc", required=True)
    args = parser.parse_args()
    start(args.start_utc)
    interruptible()
    control()
