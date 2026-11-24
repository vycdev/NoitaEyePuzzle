"""Awake checkpoints and one-child supervision for step 1711."""

import os
import shutil
import sys
from time import sleep

from ft1578_runtime import ROOT, Child, awake, environment, free_disk, interruptible, pin, read, utc, verify, write

WORK = ROOT / "generated/multipin750_37_1711"
OUT = ROOT / "results/multipin750_37_1711_20261124"
ASSETS = WORK / "assets"
ARCHIVE = WORK / "archive"
INPUTS = WORK / "solver/inputs"
RUNS = WORK / "solver/runs"
EVALUATOR = WORK / "evaluator"
TMP = WORK / "tmp"
TIMER = ASSETS / "deadline.dylib"
NATIVE = ASSETS / "native_round"
ENDINGS = ASSETS / "endings"
STOCK = ROOT / "results/split43_1665_20261123/FREEZE.json"
OLD = ROOT / "results/pinfallback780_37_1703_20261123"
OLD_WORK = ROOT / "generated/pinfallback780_37_1703"
LABELS = ("en0", "en1", "fi0", "fi1")
CLOSEOUT = 240


def setup():
    for directory in (ASSETS, ARCHIVE, INPUTS, RUNS, EVALUATOR, TMP, WORK / "sources", OUT):
        directory.mkdir(parents=True, exist_ok=True)
    (WORK / ".gitignore").write_text("*\n!.gitignore\n")
    EVALUATOR.chmod(0o700)
    environment(TMP)
    os.environ.update(GIT_TERMINAL_PROMPT="0", GIT_CONFIG_COUNT="3",
                      GIT_CONFIG_KEY_0="pack.threads", GIT_CONFIG_VALUE_0="1",
                      GIT_CONFIG_KEY_1="fetch.parallel", GIT_CONFIG_VALUE_1="1",
                      GIT_CONFIG_KEY_2="submodule.fetchJobs", GIT_CONFIG_VALUE_2="1")
    interruptible()
    sys.dont_write_bytecode = True


def hard_end():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"]


def checkpoint(name, **fields):
    remaining = hard_end() - awake()
    path = OUT / f"{name}.json"
    row = dict(utc=utc(), awake_seconds=round(12600 - remaining, 3),
               remaining_awake_seconds=round(remaining, 3), **fields)
    write(path, row)
    print(name, fields.get("status"), row["awake_seconds"], flush=True)
    return path


def boundary(name, ceiling=None):
    end = hard_end() - CLOSEOUT
    if ceiling is not None:
        end = min(ceiling, end)
    checkpoint(f"{name}_START", status="RUNNING", free_bytes=free_disk(), deadline_awake=end)
    if end - awake() < 3:
        raise TimeoutError(f"{name} reached its awake deadline")
    return end


def inputs(tag):
    return INPUTS / f"{tag}.packet.json", INPUTS / f"{tag}.root.json"


def answer_path(tag):
    return EVALUATOR / f"{tag}.answer.json"


def copy(source, target, expected):
    verify(expected, source)
    shutil.copy2(source, target)
    return verify(expected, target)


def child(entry, args, label, cap, directory=TMP):
    if cap < 3:
        raise TimeoutError(f"Less than three awake seconds for {label}")
    log = directory / f"{label}-{int(awake()*1000)}.log"
    worker = Child(entry, args, log, cap)
    try:
        while worker.result is None:
            worker.poll("threads" if worker.peak_threads > 1 else None)
            if worker.result is None:
                sleep(.2)
    finally:
        if worker.result is None:
            worker.poll("interrupted")
        result = worker.result | dict(log=pin(log), label=label)
        write(log.with_suffix(".timing.json"), result)
        print(label, result["returncode"], round(result["awake_seconds"], 2), result["watchdog"], flush=True)
    return result


def external(command, label, cap, directory=TMP):
    return child("pf1703_worker.py", ("exec", *command), label, cap, directory)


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


def at(spec):
    return ROOT / verify(spec)["path"]
