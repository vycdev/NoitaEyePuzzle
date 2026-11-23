"""Awake budget, read-only long-job receipt, and owned-child supervision."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from time import sleep

from ft1578_runtime import ROOT, Child, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from ss1686_run import committed, seal

WORK = ROOT / "generated/smoothseed43_1691"
OUT = ROOT / "results/smoothseed43_1691_20261123"
INPUTS = WORK / "solver/inputs"
RUNS = WORK / "solver/runs"
EVALUATOR = WORK / "evaluator"
ASSETS = WORK / "assets"
TMP = WORK / "tmp"
LANE1 = ROOT.with_name("NoitaEyePuzzle")
STOCK = ROOT / "results/split43_1665_20261123/FREEZE.json"
TIMER = ASSETS / "deadline.dylib"
NATIVE = ASSETS / "native_round"
PYTHON = Path("/Users/vycdev/eyeloop/venv/bin/python")
HARD_SECONDS = 12600
CLOSEOUT_SECONDS = 180


def setup():
    environment(TMP)
    interruptible()
    if not (OUT / "START.json").exists():
        started = datetime.fromisoformat("2026-11-23T11:49:24+00:00")
        elapsed = (datetime.now(timezone.utc) - started).total_seconds()
        write(OUT / "START.json", dict(start_utc=started.isoformat(), start_awake=awake() - elapsed,
                                     elapsed_before_clock_anchor=elapsed, hard_awake_seconds=HARD_SECONDS,
                                     initial_free_bytes=free_disk(), threads_per_child=1, child_limit_gib=5))


def hard_end():
    return read(OUT / "START.json")["start_awake"] + HARD_SECONDS


def checkpoint(name, **fields):
    remaining = hard_end() - awake()
    path = OUT / f"{name}.json"
    write(path, dict(utc=utc(), awake_seconds=round(HARD_SECONDS - remaining, 3),
                     remaining_awake_seconds=round(remaining, 3), **fields))
    print(name, fields.get("status"), round(HARD_SECONDS - remaining, 3), flush=True)
    return path


def boundary(name):
    end = hard_end() - CLOSEOUT_SECONDS
    checkpoint(f"{name}_START", status="RUNNING", free_bytes=free_disk(), deadline_awake=end)
    longjob()
    if awake() >= end:
        raise TimeoutError(f"{name}: hard awake budget reserved for closeout")
    return end


def inputs(tag):
    return INPUTS / f"{tag}.packet.json", INPUTS / f"{tag}.root.json"


def copy(source, target, expected):
    verify(expected, source)
    shutil.copy2(source, target)
    return verify(expected, target)


def child(entry, args, label, cap, directory=TMP, *, interrupt_after=None):
    if cap < 3:
        raise TimeoutError(f"Insufficient awake time for {label}")
    log = directory / f"{label}-{int(awake()*1000)}.log"
    worker = Child(entry, args, log, cap)
    try:
        while worker.result is None:
            why = "threads" if worker.peak_threads > 1 else None
            if interrupt_after is not None and worker.elapsed >= interrupt_after:
                why = "resume_rehearsal"
            worker.poll(why)
            if worker.result is None:
                sleep(.30)
    finally:
        if worker.result is None:
            worker.poll("interrupted")
        timing = worker.result | dict(log=pin(log), label=label)
        write(log.with_suffix(".timing.json"), timing)
        print(label, timing["returncode"], round(timing["awake_seconds"], 2), timing["watchdog"], flush=True)
    return timing


def external(command, label, cap, directory=TMP):
    return child("ss1691_run.py", ("exec", *command), label, cap, directory)


def success(timing):
    if timing["returncode"] or timing["watchdog"]:
        raise RuntimeError(f"Child failed, see {timing['log']['path']}")


def status(raw, timing):
    state = raw.get("status", "ERROR")
    if timing["watchdog"] == "time" and state in ("RUNNING", "TIME_CAP", "ERROR"):
        return "TIME_CAP"
    if timing["watchdog"] or timing["returncode"]:
        return "ERROR"
    return state


def longjob():
    final = OUT / "LONGJOB_1578_83FI_FINAL.json"
    if final.exists():
        return read(final)
    log = Path("/Users/vycdev/eyeloop/longjob/job.log")
    if not log.exists():
        return dict(status="LOG_UNAVAILABLE")
    events = [line for line in log.read_text().splitlines() if " 83-fi-full:" in line]
    if not events:
        return dict(status="LOG_EVENT_UNAVAILABLE")
    event = events[-1]
    terminal = re.search(r": ([A-Z_]+) after ([0-9.]+)s$", event)
    if terminal is None:
        return dict(status="RUNNING", event=event)
    clone = ROOT.with_name("NoitaEyePuzzle-longjob-fulltextlong_1578_20261122")
    report = clone / "results/fulltextlong_1578_20261122"
    bulk = report / "generated"
    ledger = read(bulk / "LEDGER.json")
    receipt = ledger["finished"].get("83-fi-full")
    if receipt is None:
        return dict(status="FINAL_RECEIPT_PENDING", event=event)
    attempt = ledger["attempts"]["83-fi-full"][-1]["number"]
    snapshot_path = bulk / f"units/83-fi-full/attempt-{attempt:03}/SNAPSHOT.json"
    snapshot = read(snapshot_path)
    grade = {"CERTIFIED": "certified key", "TIME_CAP": "time cap", "UNSAT": "UNSAT"}.get(terminal[1])
    if grade is None:
        raise ValueError(f"Unexpected long-job grade: {event}")
    certificates = snapshot["certificates"]
    verified = []
    if certificates:
        from nj1606_common import replay

        spec = read(report / "INPUTS.json")["units"]["83-fi-full"]["packet"]
        path = clone / spec["path"]
        verify(spec, path)
        packet = read(path)
        for certificate in certificates:
            verified.append(replay(packet, certificate.get("witness", certificate), "L1249"))
    assert grade != "certified key" or verified
    row = dict(status=terminal[1], grade=grade, event=event, seconds=float(terminal[2]),
               finished_receipt=receipt, snapshot=pin(snapshot_path), all_nine_replays=verified,
               compact_snapshot=snapshot | {"certificates": [
                   {k: v for k, v in certificate.items() if k != "witness"}
                   for certificate in certificates]})
    write(final, row)
    return row
