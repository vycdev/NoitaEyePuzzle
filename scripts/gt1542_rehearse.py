"""Exercise the long-job path only on the opened step 1537 rehearsal pair."""
from dataclasses import replace
import os
from pathlib import Path
import signal
import time

from gt1542_runtime import (BULK, OUT, PRIOR, PYTHON, ROOT, WORK, Child, copy_pin, local_pin, remaining,
                            setup, stage, utc, write)
from sc1409_replay_io import native_input, parse, read, verify

ROOT_CELL, SHUFFLE = "391-open-fi0", "391-en1-shuffle"
JOB = ROOT / "scripts/gt1542_job.py"


def prepare():
    old = read(PRIOR)["cases"]
    directory = WORK / "rehearsal"
    directory.mkdir(mode=0o700, exist_ok=True)
    cells, answers, provenance = {}, {}, {}
    for kind, label, cap in (("root", ROOT_CELL, 600), ("shuffle", SHUFFLE, 60)):
        spec = old[label]
        original = Path(verify(spec["packet"])["path"])
        case = parse(original)
        dest = directory / f"{label}.txt"
        relative = replace(case, lm=f"assets/{Path(case.lm).name}", source_model=f"assets/{Path(case.source_model).name}")
        native_input(relative, dest, 1200)
        assert dest.read_text().replace(relative.lm, case.lm).replace(relative.source_model, case.source_model) == original.read_text()
        root = copy_pin(spec["root"], Path(spec["root"]["path"]), directory / f"{label}.root.json")
        cells[label] = dict(packet=local_pin(dest), root=root, kind=kind, cap=cap)
        provenance[label] = spec
        if kind == "root":
            # The rehearsal answer is already opened synthetic development evidence.
            answer = read(verify(spec["answer"])["path"])
            answer_path = directory / "opened-answer.json"
            write(answer_path, {"key": answer})
            answers[label] = local_pin(answer_path)
    write(WORK / "rehearsal.json", dict(order=[ROOT_CELL, SHUFFLE], cells=cells, sealed_answers=answers,
                                       opened_development_provenance=provenance))


def ready(child, directory):
    progress_path = directory / "PROGRESS.json"
    if child.poll():
        raise RuntimeError("Rehearsal stopped before an active shuffle was available")
    if not progress_path.exists():
        return False
    progress = read(progress_path)
    active = progress["active"].get(SHUFFLE)
    if not active:
        return False
    # Wait for a live solver snapshot, so the interrupted cell really ran.
    return (directory / "cells" / SHUFFLE / active["attempt"] / "pool.json").is_file()


def supervise(directory, cap, resume):
    if remaining() < cap:
        raise TimeoutError("Insufficient awake time for rehearsal")
    suffix = "resume" if resume else "before-stop"
    return Child(cap, lambda _: [PYTHON, "-B", JOB, "--rehearsal", *(["--resume"] if resume else [])],
                 directory / f"supervisor-{suffix}.log")


def wait(child):
    while not child.poll():
        time.sleep(.3)
    return child.receipt()


def stop_job(child):
    if child.proc.returncode is not None:
        return child.receipt()
    child.proc.send_signal(signal.SIGTERM)
    stop_at = child.elapsed + 15
    while not child.poll() and child.elapsed < stop_at:
        time.sleep(.3)
    if child.proc.returncode is None:
        child.stop("supervisor_unresponsive")
    return child.receipt()


def rehearse():
    stage("STAGE3_START", status="RUNNING", workers=1)
    prepare()
    directory = BULK / "rehearsal"
    directory.mkdir(parents=True, exist_ok=True)
    root = directory / "cells" / ROOT_CELL
    shuffle = directory / "cells" / SHUFFLE
    before = supervise(directory, 690, resume=False)
    try:
        while not ready(before, directory):
            time.sleep(.4)
        continuity_paths = sorted(path for path in root.rglob("*") if path.is_file())
        saved = [(local_pin(path), path.stat().st_ino, path.stat().st_mtime_ns) for path in continuity_paths]
        assert len(saved) >= 5 and read(root / "COMPLETE.json")["status"] == "DONE"
        assert not (shuffle / "COMPLETE.json").exists()
        stop_utc = utc()
        terminated = stop_job(before)
        assert terminated["returncode"] == 130 and not terminated["watchdog"]
        interrupted = read(shuffle / "attempt-001/EXIT.json")
        assert interrupted["status"] == "INTERRUPTED" and interrupted["timing"]["reaped"]
        assert interrupted["timing"]["returncode"] == -signal.SIGKILL
        assert not (directory / "OUTPUT_SEAL.json").exists()
    finally:
        stop_job(before)

    resumed = supervise(directory, 240, resume=True)
    try:
        timing = wait(resumed)
        assert timing["returncode"] == 0 and not timing["watchdog"]
    finally:
        stop_job(resumed)
    unchanged = all(pin == local_pin(path) and (ino, mtime) == (path.stat().st_ino, path.stat().st_mtime_ns)
                    for path, (pin, ino, mtime) in zip(continuity_paths, saved, strict=True))
    assert unchanged and sorted(x.name for x in root.glob("attempt-*")) == ["attempt-001"]
    new_start = read(shuffle / "attempt-002/START.json")
    assert new_start["fresh_snapshot"] and read(shuffle / "COMPLETE.json")["attempt"] == "attempt-002"
    assert interrupted == read(shuffle / "attempt-001/EXIT.json")
    grade = read(directory / "RESULT.json")
    assert grade["status"] == "PASS" and grade["hits"] == 1 and grade["silent_shuffles"] == 1
    stage("STAGE3", status="PASS", rehearsal=grade, output=local_pin(directory / "RESULT.json"),
          interruption=dict(signaled_utc=stop_utc, outer=terminated, cell=interrupted,
                            first_attempt=local_pin(shuffle / "attempt-001/EXIT.json")),
          resume=dict(supervisor=timing, finished_artifacts_unchanged=len(saved),
                      finished_hashes=[entry[0] for entry in saved], root_attempts=1,
                      restarted_cell=SHUFFLE, restarted_attempt="attempt-002", fresh_snapshot=True,
                      restart_start=local_pin(shuffle / "attempt-002/START.json")),
          grader=read(directory / "GRADER_RUN.json"))


if __name__ == "__main__":
    setup()
    os.umask(0o077)
    os.environ["LONGJOB_WORKERS"] = "1"
    rehearse()
