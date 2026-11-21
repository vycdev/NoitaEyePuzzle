"""Rehearse the published job using an isolated checkout and opened practice inputs."""
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time

from cg1551_pins import PINS
from cg1551_prepare import OPENED, REHEARSAL
from cg1551_runtime import (BULK, OUT, PYTHON, ROOT, SOLVER, WORK, Child, awake, free_disk,
                            local_pin, remaining, setup, stage, verify_local, write)
from sc1409_replay_io import read

ISLAND = WORK / "checkout"
EVIDENCE = BULK / "rehearsal"


def git(repo, *args, input_text=None):
    free_disk()
    return subprocess.check_output(["git", "-C", repo, *args], text=True, input=input_text, timeout=120).strip()


def checkout():
    revision = git(ROOT, "rev-parse", "HEAD")
    git(ROOT, "merge-base", "--is-ancestor", revision, "origin/main")
    subprocess.run(["git", "clone", "--shared", "--no-checkout", str(ROOT), str(ISLAND)],
                   check=True, timeout=120)
    pins = read(PINS)
    checked = {"/" + pin["path"] for pin in pins["frozen"] if not Path(pin["path"]).is_absolute()}
    checked.update({"/scripts/", f"/{OUT.relative_to(ROOT)}/"})
    git(ISLAND, "sparse-checkout", "set", "--no-cone", "--stdin",
        input_text="\n".join(sorted(checked)) + "\n")
    git(ISLAND, "checkout", "--detach", revision)
    assert git(ISLAND, "rev-parse", "HEAD") == revision
    assert not git(ISLAND, "status", "--porcelain", "--untracked-files=no")
    for spec in pins["solver_export"]:
        path = verify_local(spec)
        destination = ISLAND / path.relative_to(ROOT)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)
    for source in (REHEARSAL, *OPENED.iterdir()):
        destination = ISLAND / source.relative_to(ROOT)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    (ISLAND / WORK.relative_to(ROOT) / ".gitignore").write_text("*\n")
    assert not (ISLAND / WORK.relative_to(ROOT) / "evaluator").exists()
    assert not (ISLAND / SOLVER.relative_to(ROOT) / "inputs").exists()
    return revision


def stop_controller(child):
    if child.proc.returncode is not None:
        return
    try:
        os.kill(child.proc.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    deadline = awake() + 20
    while awake() < deadline:
        if child.poll():
            return
        time.sleep(.25)
    child.stop("controller_stop_timeout")


def run():
    stage("STAGE3_START", status="RUNNING")
    assert remaining() > 3000
    revision = checkout()
    folder = ISLAND / BULK.relative_to(ROOT) / "rehearsal"
    marker = folder / "cells/opened-en0/COMPLETE.json"
    active = folder / "cells/opened-shuffle/attempt-001/RUNNING.json"
    snapshot = folder / "cells/opened-shuffle/attempt-001/outputs/pool.json"
    os.environ["LONGJOB_WORKERS"] = "1"

    def invoke(_):
        return [PYTHON, "-B", "scripts/cg1551_job.py", "--rehearsal", "--resume"]

    first = Child(930, invoke, WORK / "tmp/rehearse-first.log", cwd=ISLAND)
    try:
        while not (marker.is_file() and active.is_file() and snapshot.is_file()):
            if first.elapsed >= 900 or first.poll():
                raise RuntimeError("Rehearsal exited or timed out before interruption")
            time.sleep(1)
        root = read(marker)
        assert root["C1"] is not None and root["status"] == "DONE"
        initial, mtime = local_pin(marker), marker.stat().st_mtime_ns
        os.kill(first.proc.pid, signal.SIGTERM)
        deadline = awake() + 20
        while not first.poll():
            assert awake() < deadline, "Controller did not reap its child after SIGTERM"
            time.sleep(.25)
        first_receipt = first.receipt()
        assert first_receipt["returncode"] == 130 and first_receipt["watchdog"] is None
    finally:
        stop_controller(first)
    interrupted = read(snapshot.parents[1] / "EXIT.json")
    assert interrupted["status"] == "INTERRUPTED" and interrupted["timing"]["reaped"]
    progress = read(folder / "PROGRESS.json")
    assert progress["status"] == "INTERRUPTED" and set(progress["finished"]) == {"opened-en0"}
    saved_progress = WORK / "tmp/rehearse-interrupted.json"
    write(saved_progress, progress)

    second = Child(930, invoke, WORK / "tmp/rehearse-resume.log", cwd=ISLAND)
    try:
        while not second.poll():
            assert second.elapsed < 900, "Resume exceeded its watchdog cap"
            time.sleep(1)
        resume = second.receipt()
        assert resume["returncode"] == 0 and resume["watchdog"] is None, resume
    finally:
        stop_controller(second)
    assert local_pin(marker) == initial and marker.stat().st_mtime_ns == mtime
    assert [path.name for path in marker.parent.glob("attempt-*")] == ["attempt-001"]
    shuffle_marker = read(folder / "cells/opened-shuffle/COMPLETE.json")
    assert shuffle_marker["attempt"] == "attempt-002" and shuffle_marker["charged_prior_seconds"] > 0
    result = read(folder / "RESULT.json")
    assert result["status"] == "PASS" and result["cells"]["opened-en0"]["C1"]["correct"] >= 1007

    assert not EVIDENCE.exists()
    EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(folder, EVIDENCE, ignore=shutil.ignore_patterns("assets", "RUN.lock"))
    shutil.copy2(saved_progress, EVIDENCE / "INTERRUPTED_PROGRESS.json")
    for receipt in (first_receipt, resume):
        log = verify_local(receipt["log"])
        preserved = EVIDENCE / log.name
        shutil.copy2(log, preserved)
        receipt["log"] = local_pin(preserved)
    stage("STAGE3", status="PASS", revision=revision, first=first_receipt, resume=resume,
          no_fresh_inputs_or_answers_in_checkout=True, reused_en0_marker_sha256=initial["sha256"],
          en0_attempts=1, shuffle_attempts=2, retained=local_pin(EVIDENCE / "RESULT.json"),
          planted_correct=result["cells"]["opened-en0"]["C1"]["correct"],
          first_certificate_seconds=result["cells"]["opened-en0"]["first_certificate_seconds"],
          shuffle_status=result["cells"]["opened-shuffle"]["solver_status"], interrupted_child=interrupted,
          result=result)
    shutil.rmtree(ISLAND)


if __name__ == "__main__":
    setup()
    run()
