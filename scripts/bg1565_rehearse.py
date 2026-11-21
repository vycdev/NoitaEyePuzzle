"""Run the published controller on opened practice inputs and interrupt a live child."""
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time

from bg1565_pins import PINS
from bg1565_prepare import OPENED, REHEARSAL, practice_inputs
from bg1565_runtime import (BULK, OUT, PYTHON, ROOT, RULE, WORK, Child, awake, free_disk, local_pin,
                            remaining, setup, stage, verify_local, write)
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
    pins, protocol = read(PINS), read(OUT / "PROTOCOL.json")
    include = {"/" + pin["path"] for pin in pins["frozen"] if not Path(pin["path"]).is_absolute()}
    include.update({"/scripts/", f"/{OUT.relative_to(ROOT)}/"})
    excluded = ["!/scripts/tp1564_*", "!/scripts/ug1560_*", "!/scripts/uf1562_*"]
    git(ISLAND, "sparse-checkout", "set", "--no-cone", "--stdin",
        input_text="\n".join([*sorted(include), *excluded]) + "\n")
    git(ISLAND, "checkout", "--detach", revision)
    assert git(ISLAND, "rev-parse", "HEAD") == revision
    assert not git(ISLAND, "status", "--porcelain", "--untracked-files=no")
    for spec in [*pins["solver_export"], protocol["engine"]]:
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
    assert not (ISLAND / WORK.relative_to(ROOT) / "solver/inputs").exists()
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


def retained_copy(folder):
    if folder.is_dir() and not EVIDENCE.exists():
        EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(folder, EVIDENCE, ignore=shutil.ignore_patterns("assets", "RUN.lock"))


def run():
    stage("STAGE3_START", status="RUNNING")
    if remaining() <= 950:
        raise TimeoutError("Insufficient awake time for the complete opened rehearsal and closeout")
    practice_inputs(tied_only=remaining() < 1900)
    revision = checkout()
    fixture = read(REHEARSAL)
    roots = fixture["batches"][0]
    folder = ISLAND / BULK.relative_to(ROOT) / "rehearsal"
    root_markers = {label: folder / "cells" / label / "COMPLETE.json" for label in roots}
    probe = folder / "cells/opened-shuffle/attempt-001"
    active = probe / "RUNNING.json"
    snapshot = probe / "outputs/pool.json"
    os.environ["LONGJOB_WORKERS"] = str(len(roots))

    def invoke(_):
        return [PYTHON, "-B", "scripts/bg1565_job.py", "--rehearsal", "--resume"]

    first = Child(730, invoke, WORK / "tmp/rehearse-first.log", cwd=ISLAND)
    try:
        while not (all(marker.is_file() for marker in root_markers.values())
                   and active.is_file() and snapshot.is_file()):
            if first.poll():
                raise RuntimeError(f"Rehearsal exited before the interruption point: {first.receipt()}")
            time.sleep(.5)
        initial = {label: (local_pin(marker)["sha256"], marker.stat().st_mtime_ns)
                   for label, marker in root_markers.items()}
    finally:
        stop_controller(first)
    first_receipt = first.receipt()
    assert first_receipt["returncode"] == 130 and first_receipt["watchdog"] is None
    interrupted = read(probe / "EXIT.json")
    assert interrupted["status"] == "INTERRUPTED" and interrupted["timing"]["reaped"]
    progress = read(folder / "PROGRESS.json")
    assert progress["status"] == "INTERRUPTED" and set(progress["finished"]) == set(roots)
    write(folder / "INTERRUPTED_PROGRESS.json", progress)

    second = Child(185, invoke, WORK / "tmp/rehearse-resume.log", cwd=ISLAND)
    try:
        while not second.poll():
            time.sleep(.5)
    finally:
        stop_controller(second)
    resume = second.receipt()
    assert resume["returncode"] == 0 and resume["watchdog"] is None, resume
    for label, marker in root_markers.items():
        assert (local_pin(marker)["sha256"], marker.stat().st_mtime_ns) == initial[label]
        assert [path.name for path in marker.parent.glob("attempt-*")] == ["attempt-001"]
    shuffle = read(probe.parent / "COMPLETE.json")
    assert shuffle["attempt"] == "attempt-002" and shuffle["charged_prior_seconds"] > 0
    result = read(folder / "RESULT.json")
    correct = {label: (result["cells"][label]["C1"] or {}).get("correct") for label in roots}
    passed = result["status"] == "PASS" and any(n is not None and n >= RULE["min_correct"]
                                                for n in correct.values())
    retained_copy(folder)
    stage("STAGE3", status="PASS" if passed else "FAIL", revision=revision, first=first_receipt, resume=resume,
          no_fresh_inputs_or_answers_in_checkout=True, resume_verified=True, arms_correct=correct,
          reused_root_markers={label: values[0] for label, values in initial.items()},
          root_attempts={label: 1 for label in roots}, shuffle_attempts=2,
          retained_result=local_pin(EVIDENCE / "RESULT.json"), interrupted_child=interrupted, result=result)
    shutil.rmtree(ISLAND)


if __name__ == "__main__":
    setup()
    try:
        run()
    except Exception as error:
        retained_copy(ISLAND / BULK.relative_to(ROOT) / "rehearsal")
        stage("STAGE3", status="ERROR", error=repr(error),
              first_log=local_pin(WORK / "tmp/rehearse-first.log") if (WORK / "tmp/rehearse-first.log").exists() else None)
        raise
