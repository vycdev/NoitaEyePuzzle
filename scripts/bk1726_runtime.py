"""Workspace, awake clock, and guarded child adapter for step 1726."""

from datetime import datetime
import os
from time import sleep

from ft1578_runtime import Child, GIB, ROOT, awake, free_disk, pin, read, utc, verify, write
import ld1719_runtime as frozen

WORK = ROOT / "generated/bracket43_1726"
OUT = ROOT / "results/bracket43_1726_20261124"
TMP = WORK / "tmp"
RUNS = WORK / "runs"
START = OUT / "START.json"
FREEZE1719 = ROOT / "results/ladder43_1719_20261124/ld1719_FREEZE.json"
GUARD = TMP / "lp1722_memory.dylib"
HARD = 14400
RESERVE = 1500


def setup(start_path=START):
    frozen.OUT, frozen.WORK, frozen.TMP, frozen.RUNS = OUT, WORK, TMP, RUNS
    frozen.PACKETS, frozen.EVALUATOR = WORK / "packets", WORK / "evaluator"
    frozen.START = start_path
    frozen.setup()


def initialize(start_utc, start_path=START):
    OUT.mkdir(parents=True, exist_ok=True)
    if not start_path.exists():
        elapsed = (datetime.fromisoformat(utc()) - datetime.fromisoformat(start_utc)).total_seconds()
        write(start_path, dict(start_utc=start_utc, start_awake=awake() - elapsed,
                               hard_awake_seconds=HARD, clock="CLOCK_UPTIME_RAW"))
    setup(start_path)


def checkpoint(label, **fields):
    now = awake()
    start = read(frozen.START)["start_awake"]
    row = dict(utc=utc(), awake_seconds=round(now - start, 3),
               remaining_awake_seconds=round(frozen.hard_end() - now, 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status"), row["awake_seconds"], flush=True)
    return row


def begin(stage, seconds):
    earliest = read(frozen.START)["start_awake"] if stage == 0 else awake()
    end = min(earliest + seconds, frozen.hard_end())
    checkpoint(f"STAGE{stage}_START", status="RUNNING", deadline_awake=end, free_bytes=free_disk())
    if awake() >= end:
        raise TimeoutError(f"Stage {stage} awake limit")
    return end


def output(label):
    return RUNS / f"bk1726_{label}.json"


def launch(entry, args, label, cap, end):
    margin = 0.5 if "-oracle-" in label else 2
    if end - awake() < cap + margin:
        raise TimeoutError(f"{label} needs a full {cap:.1f} s allocation")
    if entry in ("sp1710_worker.py", "hf1715_worker.py"):
        entry = "ld1719_worker.py"
    log = TMP / f"{label}-{int(awake()*1000)}.log"
    wrapper = lambda invoked: (entry, *(args(invoked) if callable(args) else args))
    child = Child("bk1726_exec.py", wrapper, log, cap)
    try:
        while child.poll("threads" if child.peak_threads > 1 else None) is None:
            sleep(.25)
    finally:
        if child.result is None:
            child.poll("interrupted")
        result = child.result | dict(entry=entry, label=label, log=pin(log))
        if result["returncode"] in (85, 86) and result["watchdog"] is None:
            result["watchdog"] = "memory" if result["returncode"] == 86 else "guard"
        write(log.with_suffix(".timing.json"), result)
        print(label, result["returncode"], result["watchdog"], result["awake_seconds"], flush=True)
    return result


def bind():
    import ld1719_oracle as oracle
    import ld1719_packets as packets
    import ld1719_pipeline as pipeline
    import ld1719_sources as sources

    packets.launch = oracle.launch = pipeline.launch = launch
    packets.TMP, packets.PACKETS, packets.EVALUATOR = TMP, frozen.PACKETS, frozen.EVALUATOR
    sources.WORK, sources.EVALUATOR = WORK, frozen.EVALUATOR
    pipeline.output = oracle.output = output
    caps = pipeline.bind()
    # The source and algorithm caps are pinned independently in the published freeze.
    assert read(FREEZE1719)["budgets"] == caps
    return caps
