"""Rehearse the pushed untied controller with previously opened 1558 inputs only."""
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time

from bg1565_pins import PINS
from bg1565_prepare import PROTOCOL, REHEARSAL
from bg1565_runtime import OUT as PRIOR_OUT
from un1567_common import (BULK, Child, OUT, PRACTICE, PYTHON, ROOT, WORK, awake, begin,
                           checkpoint, free_disk, local_pin, read, setup, verify_local, write)

ISLAND = WORK / "checkout"
PRIOR_FILES = ("PLAN.md", "COHORT.json", "PREFREEZE.json", "PROTOCOL.json", "PINS.json")


def git(directory, *args, input_text=None):
    free_disk()
    return subprocess.check_output(["git", "-C", directory, *args], input=input_text, text=True,
                                   timeout=120).strip()


def checkout():
    revision = git(ROOT, "rev-parse", "HEAD")
    git(ROOT, "merge-base", "--is-ancestor", revision, "origin/main")
    git(ROOT, "clone", "--shared", "--no-checkout", str(ROOT), str(ISLAND))
    pins, protocol = read(PINS), read(PROTOCOL)
    files = {"/" + item["path"] for item in pins["frozen"] if not Path(item["path"]).is_absolute()}
    files.update("/" + str((PRIOR_OUT / name).relative_to(ROOT)) for name in PRIOR_FILES)
    files.update({"/scripts/", "/" + str((OUT / "PLAN.md").relative_to(ROOT))})
    exclude = ["!/scripts/tp1564*", "!/scripts/tiepair330*", "!/scripts/me1566*", "!/scripts/muddleescape*"]
    git(ISLAND, "sparse-checkout", "set", "--no-cone", "--stdin",
        input_text="\n".join([*sorted(files), *exclude]) + "\n")
    git(ISLAND, "checkout", "--detach", revision)
    assert git(ISLAND, "rev-parse", "HEAD") == revision
    assert not git(ISLAND, "status", "--porcelain", "--untracked-files=no")

    def copy(spec):
        original = verify_local(spec)
        target = ISLAND / original.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(original, target)

    fixture = read(REHEARSAL)
    root = fixture["cells"]["opened-untied"]
    shuffle = dict(fixture["cells"]["opened-shuffle"], ties=None, cap=120)
    cells = {"opened-untied": root, "opened-shuffle": shuffle}
    for spec in (*pins["solver_export"], protocol["engine"], root["packet"], root["root"],
                 shuffle["packet"], fixture["answer"]):
        copy(spec)
    target = ISLAND / PRACTICE.relative_to(ROOT)
    target.parent.mkdir(parents=True, exist_ok=True)
    write(target, dict(fixture, cells=cells, batches=[["opened-untied"], ["opened-shuffle"]]))
    assert not (ISLAND / "generated/bg1565/evaluator").exists()
    assert not (ISLAND / "generated/bg1565/solver/inputs").exists()
    return revision


def controller(label, cap):
    os.environ["LONGJOB_WORKERS"] = "1"
    return Child(cap, lambda _: [PYTHON, "-B", "scripts/un1567_job.py", "--rehearsal", "--resume"],
                 WORK / "tmp" / f"rehearse-{label}.log", cwd=ISLAND)


def finish_controller(child):
    if child.proc.returncode is None:
        try:
            os.kill(child.proc.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        while not child.poll():
            time.sleep(.25)
    return child.receipt()


def metadata(path):
    return dict(sha256=local_pin(path)["sha256"], mtime_ns=path.stat().st_mtime_ns)


def attempt():
    revision = checkout()
    directory = ISLAND / BULK.relative_to(ROOT) / "rehearsal"
    progress = directory / "PROGRESS.json"
    root_done = directory / "cells/opened-untied/COMPLETE.json"
    shuffle = directory / "cells/opened-shuffle"
    first_shuffle = shuffle / "attempt-001"
    shuffle_snapshot = first_shuffle / "outputs/pool.json"
    progress_times = []
    first = controller("first", 780)
    try:
        while not (root_done.is_file() and shuffle_snapshot.is_file()):
            if first.poll():
                raise RuntimeError(f"Stopped before the shuffle interruption: {first.receipt()}")
            if progress.is_file():
                stamp = progress.stat().st_mtime_ns
                if not progress_times or stamp != progress_times[-1][0]:
                    progress_times.append((stamp, awake()))
            time.sleep(.5)
        initial = metadata(root_done)
    finally:
        first_receipt = finish_controller(first)
    assert first_receipt["returncode"] == 130 and first_receipt["watchdog"] is None, first_receipt
    stopped = read(first_shuffle / "EXIT.json")
    assert stopped["status"] == "INTERRUPTED" and stopped["timing"]["reaped"]
    interrupted = read(progress)
    assert interrupted["status"] == "INTERRUPTED" and set(interrupted["finished"]) == {"opened-untied"}
    write(directory / "INTERRUPTED_PROGRESS.json", interrupted)
    assert len(progress_times) >= 3
    max_interval = max(right[1] - left[1] for left, right in zip(progress_times, progress_times[1:]))
    assert max_interval < 1800

    second = controller("resume", 275)
    try:
        while not second.poll():
            time.sleep(.5)
    finally:
        resume_receipt = finish_controller(second)
    assert resume_receipt["returncode"] == 0 and resume_receipt["watchdog"] is None, resume_receipt
    assert metadata(root_done) == initial
    assert [path.name for path in root_done.parent.glob("attempt-*")] == ["attempt-001"]
    resumed = read(shuffle / "COMPLETE.json")
    assert resumed["attempt"] == "attempt-002" and resumed["charged_prior_seconds"] > 0
    assert resumed["raw"], "Resumed shuffle produced no solver snapshot"
    root = read(root_done)
    grader = read(directory / "GRADER_RUN.json")
    assert all(row["timing"]["reaped"] for row in (root, resumed))
    assert grader["reaped"] and grader["returncode"] == 0
    assert root["tie_clauses"] == resumed["tie_clauses"] == 0
    result = read(directory / "RESULT.json")
    assert read(progress)["status"] == result["status"]
    recipe = dict(revision=revision, first=first_receipt, interrupted_shuffle=stopped,
                  resume=resume_receipt, progress_updates=len(progress_times),
                  max_observed_progress_interval_seconds=round(max_interval, 3), resumed_null=resumed["timing"],
                  root_marker_unchanged=initial, root_attempts=1, shuffle_attempts=2,
                  shuffle_charged_prior_seconds=resumed["charged_prior_seconds"], workers_env=1,
                  no_fresh_inputs_in_checkout=True, grader=grader, resume_verified=True,
                  opened_result=result)
    retained = BULK / "rehearsal"
    shutil.copytree(directory, retained, ignore=shutil.ignore_patterns("assets", "RUN.lock"))
    recipe["retained_result"] = local_pin(retained / "RESULT.json")
    return recipe


def rehearse():
    begin("STAGE2", reserve=1200)
    try:
        receipt = attempt()
    except Exception as error:
        logs = {}
        for label in ("first", "resume"):
            path = WORK / "tmp" / f"rehearse-{label}.log"
            if path.exists():
                logs[label] = path.read_text(errors="replace")[-2500:]
        checkpoint("STAGE2", status="FAIL", error=repr(error), logs=logs)
        raise
    finally:
        if ISLAND.is_dir():
            shutil.rmtree(ISLAND)
    checkpoint("STAGE2", status="PASS", checkout_removed=True, **receipt)


if __name__ == "__main__":
    setup()
    rehearse()
