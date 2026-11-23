"""Run the bounded 43-card hidden-letter practice panels."""

from dataclasses import dataclass
from datetime import datetime
import os
from pathlib import Path
import subprocess
import sys
import time

from ft1578_runtime import Child, ROOT, awake, environment, interruptible, pin, read, utc, verify, write

OLD = ROOT / "generated/hiddenengine43_1699"
OLD_OUT = ROOT / "results/hiddenengine43_1699_20261123"
WORK = ROOT / "generated/multistart43_1705"
OUT = ROOT / "results/multistart43_1705_20261123"
TMP = WORK / "tmp"
LABELS = ("LJ-EN", "EN-76681", "FI-1665")
BASELINE = dict(zip(LABELS, (918, 153, 848), strict=True))
START_UTC = "2026-11-23T18:25:51+00:00"
HARD = 12600
BUDGET = {"STAGE0": 1500, "STAGE1": 1800, "STAGE2": 3000, "STAGE3": 3600,
          "STAGE4": HARD, "OPTIONAL": 1200}
CLOSEOUT = 180


def checkpoint(name, **fields):
    now = awake()
    start = read(OUT / "START.json")["start_awake"]
    write(OUT / f"{name}.json", dict(utc=utc(), elapsed_awake_s=now - start,
                                     left_awake_s=HARD - (now - start), **fields))
    print(name, fields.get("status", ""), round(now - start, 2), flush=True)


def setup():
    OUT.mkdir(parents=True, exist_ok=True)
    environment(TMP)
    interruptible()
    for name in ("baseline", "oracle", "starts", "search", "inputs", "selected"):
        (WORK / name).mkdir(exist_ok=True)
    if not (OUT / "START.json").exists():
        wall_elapsed = (datetime.fromisoformat(utc()) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(OUT / "START.json", dict(start_utc=START_UTC, sampled_utc=utc(),
                                      start_awake=awake() - wall_elapsed, hard_awake_s=HARD,
                                      clock="CLOCK_UPTIME_RAW, initialized from first UTC sample on the always-awake Mac",
                                      memory_per_child_bytes=5 << 30, workers=2))


def remaining():
    return read(OUT / "START.json")["start_awake"] + HARD - awake()


def boundary(stage):
    now = awake()
    end = min(now + BUDGET[stage], now + remaining() - CLOSEOUT)
    receipt = OUT / f"{stage}_START.json"
    if receipt.exists():
        return read(receipt)["deadline_awake"]
    checkpoint(receipt.stem, status="RUNNING", deadline_awake=end, budget_awake_s=BUDGET[stage])
    return end


@dataclass
class Job:
    tag: str
    cap: float
    args: object
    entry: str = "ms1705_worker.py"


def supervise(jobs, end):
    """Start two single-threaded children and reap both even on a controller error."""
    queue = iter(jobs)
    active, reports = {}, {}
    try:
        while True:
            while len(active) < 2:
                task = next(queue, None)
                if task is None:
                    break
                cap = min(task.cap, end - awake())
                if cap < 3:
                    reports[task.tag] = dict(watchdog="stage_deadline", returncode=None,
                                             cpu_seconds=0, awake_seconds=0, reaped=True)
                    continue
                active[task.tag] = Child(task.entry, task.args, TMP / f"{task.tag}.log", cap)
            if not active:
                return reports
            for tag, proc in list(active.items()):
                report = proc.poll("threads" if proc.peak_threads > 1 else None)
                if report is None:
                    continue
                reports[tag] = report
                write(TMP / f"{tag}.timing.json", report)
                print(tag, report["returncode"], report["watchdog"],
                      round(report["awake_seconds"], 2), flush=True)
                del active[tag]
            if active:
                time.sleep(.25)
    finally:
        for proc in active.values():
            proc.poll("interrupted")


def opened(label, shuffle=False):
    tag = f"{label}-960" + ("-shuffle" if shuffle else "")
    return tuple(OLD / "inputs" / f"{tag}.{field}.json" for field in ("packet", "root"))


def answer(label):
    return OLD / "evaluator" / f"{label}.json"


def good(timing):
    return timing["returncode"] == 0 and timing["watchdog"] is None


def stage0():
    end = boundary("STAGE0")
    archive = read(OLD_OUT / "FREEZE.json")
    for label in LABELS:
        for path, field in zip(opened(label), ("packet", "root"), strict=True):
            verify(archive["inputs"][f"{label}-960"][field], path)
        verify(archive["opened_evaluator"][label]["answer"], answer(label))
    for name in ("rank.dylib", "deadline.dylib"):
        verify(archive["assets"][name])
    base = WORK / "baseline"
    jobs = [Job(f"baseline-{label}", 240, ("proposal", opened(label)[0], base / f"{label}.json"),
                "he1699_engine.py") for label in LABELS]
    jobs.extend(Job(f"known-{label}", 240,
                    ("known", base / f"{label}.known.json", *opened(label), answer(label)),
                    "he1699_engine.py") for label in LABELS)
    jobs.append(Job("tiny-frozen-engine", 240, ("tiny", base / "tiny.json"), "he1699_engine.py"))
    timings = supervise(jobs, end)
    counts = {label: read(base / f"{label}.json")["prefix_hits"] for label in LABELS
              if good(timings[f"baseline-{label}"])}
    passed = counts == BASELINE and all(map(good, timings.values()))
    checkpoint("BASELINE", status="REPRODUCED" if passed else "STOP",
               expected=BASELINE, actual=counts, timings=timings,
               known={label: read(base / f"{label}.known.json") for label in LABELS},
               tiny=read(base / "tiny.json"))
    return passed


def stage1(retry=False):
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = boundary("STAGE1")
    label = "EN-76681"
    packet, root = opened(label)
    original = OLD / "runs" / f"{label}-960"
    directory = WORK / "oracle"
    search = directory / "admission.json"
    frozen_proposal = original / "CORE.proposal.json"
    frozen_search = original / "CORE.raw.json"
    frozen_ranks = original / "diagnostic.json"
    published = read(OLD_OUT / "STAGE2_OPENED.json")["cases"]["CORE"][f"{label}-960"]
    verify(published["raw"], frozen_search)
    verify(published["shared_proposal"], frozen_proposal)

    def admission(started):
        return ("oracle-admit", packet, root, frozen_proposal, answer(label), frozen_search,
                frozen_ranks, search, started, min(1800, end - started), os.getpid())

    fixed = directory / "fixed-names.json"
    if retry:
        retried = supervise([Job("oracle-admission-retry", 1800, admission)], end)
        timing = read(OUT / "STAGE1.json")["timings"] | retried
    else:
        jobs = [Job("oracle-admission", 1800, admission),
                Job("oracle-fixed-names", 240, ("oracle-names", packet, answer(label), fixed))]
        timing = supervise(jobs, end)
    injected = read(search.with_suffix(".proposal.json")) or {}
    result = read(search) or {}
    estimate = read(fixed.with_suffix(".ranks.json"))
    run_timing = timing["oracle-admission-retry" if retry else "oracle-admission"]
    status = result.get("status", "ERROR") if good(run_timing) else "ERROR"
    grade = None
    if status == "REPLAY":
        from nj1606_common import grade as grade_key

        score = grade_key(read(packet), read(answer(label)), result["certificate"]["witness"], "L1249")
        grade = {key: score[key] for key in ("correct", "hidden_correct", "ciphertext_equivalent", "residuals")}
    checkpoint("STAGE1", status="REPORT_ONLY", pinned_reset=estimate,
               admission=dict(status=status, planted_rows=injected.get("injected_rows"),
                              initial_rank=injected.get("injected_rank"), nominal_cap_s=1800,
                              first_choice_hits=injected.get("prefix_hits"),
                              elapsed_s=result.get("elapsed"), final_cuts=result.get("cutoffs"),
                              physical=result.get("physical"), grade=grade,
                              raw=pin(search) if search.exists() else None,
                              proposal=pin(search.with_suffix(".proposal.json")) if injected else None),
               timings=timing)


if __name__ == "__main__":
    setup()
    if sys.argv[1] == "baseline":
        sys.exit(0 if stage0() else 1)
    if sys.argv[1] == "tiny":
        path = WORK / "baseline/multistart-tiny.json"
        timing = supervise([Job("tiny-multistart", 30, ("tiny", path))], boundary("STAGE0"))
        passed = good(timing["tiny-multistart"]) and read(path)["status"] == "PASS"
        checkpoint("STAGE0", status="PASS" if passed else "STOP", reproduction=pin(OUT / "BASELINE.json"),
                   new_path=read(path), timings=timing)
        sys.exit(0 if passed else 1)
    if sys.argv[1] == "oracle":
        stage1()
    if sys.argv[1] == "oracle-retry":
        stage1(retry=True)
    if sys.argv[1] == "panel":
        from ms1705_panel import optional, stage2, stage3, stage4

        if stage2():
            if stage3():
                stage4()
            else:
                checkpoint("STAGE4", status="UNOPENED_OPENED_GATE")
        else:
            checkpoint("STAGE3", status="UNRUN_PILOT_GATE")
            checkpoint("STAGE4", status="UNOPENED_PILOT_GATE")
        optional()
