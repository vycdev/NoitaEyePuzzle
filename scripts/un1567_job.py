"""Run the untied Noita puzzle gate and seal all eight outputs before grading."""
import argparse
import fcntl
import os
from pathlib import Path
import signal
import time

from bg1565_job import Attempt, HEARTBEAT, marker_path, progress, verify_completed
from bg1565_pins import PINS, pushed
from bg1565_prepare import COHORT, PLAN as OLD_PLAN, PREFREEZE, PROTOCOL
from bg1565_runtime import ARM, PLANTS, RULE, SHUFFLES, SOLVER
from un1567_common import (BULK, Child, OUT, PLAN, PRACTICE, PYTHON, ROOT, awake, free_disk,
                           local_pin, read, setup, verify_local, write)

ROOTS = tuple(f"{name}-untied" for name in PLANTS)
BATCHES = [list(labels) for labels in (ROOTS[:2], ROOTS[2:], SHUFFLES[:2], SHUFFLES[2:])]
GRADER = ROOT / "scripts/un1567_grade.py"
THRESHOLDS = (1200, 3600, 7200)


def panel(rehearsal):
    if rehearsal:
        practice = read(PRACTICE)
        assert practice["batches"] == [["opened-untied"], ["opened-shuffle"]]
        assert not (SOLVER / "inputs").exists() and not (SOLVER.parent / "evaluator").exists()
        assert practice["cells"]["opened-untied"]["cap"] == 600
        assert practice["cells"]["opened-shuffle"]["cap"] == 120
        return practice
    cohort = read(COHORT)
    assert cohort["sealed_before_recovery"]
    return dict(batches=BATCHES, answers_sha256=cohort["answers_sha256"],
                cells={label: dict(cohort["cells"][label], ties=None) for label in (*ROOTS, *SHUFFLES)})


def checked_inputs(rehearsal):
    pins = {path: pushed(path.relative_to(ROOT)) for path in (PLAN, OLD_PLAN, COHORT, PREFREEZE, PROTOCOL, PINS)}
    assert pins[OLD_PLAN]["sha256"] in PLAN.read_text()
    protocol = read(PROTOCOL)
    assert protocol["pins"] == pins[PINS] and protocol["cohort"] == pins[COHORT]
    assert protocol["prefreeze"] == pins[PREFREEZE]
    assert protocol["arm"] == ARM and protocol["rule"] == RULE
    assert protocol["timing_thresholds_awake"] == list(THRESHOLDS)
    engine = verify_local(protocol["engine"])
    assert engine == SOLVER / "scripts/bg1565_worker.py"
    assert engine.read_bytes() == (ROOT / "scripts/bg1565_worker.py").read_bytes()
    specs = read(PINS)
    assert specs["seed"] == ARM["seed"]
    for spec in (*specs["frozen"], *specs["solver_export"], *protocol["program"]):
        verify_local(spec)
    if not rehearsal:
        for file in ("STAGE0.json", "STAGE2.json"):
            pushed((OUT / file).relative_to(ROOT))
            assert read(OUT / file)["status"] == "PASS"
        assert read(OUT / "STAGE2.json")["resume_verified"]
    inputs = panel(rehearsal)
    for label, cell in inputs["cells"].items():
        assert cell["ties"] is None
        if not rehearsal:
            assert cell["cap"] == ARM["root_seconds" if label in ROOTS else "shuffle_seconds"]
            assert cell["kind"] == ("root" if label in ROOTS else "shuffle")
        for field in ("packet", "root"):
            verify_local(cell[field])
    return inputs


def sealed(directory, order, rehearsal):
    return dict(order=order, completed={label: local_pin(marker_path(directory, label)) for label in order},
                panel=local_pin(PRACTICE if rehearsal else COHORT), plan=local_pin(PLAN),
                protocol=local_pin(PROTOCOL))


def run(directory, inputs, workers, resume, lock_fd, rehearsal, stopped):
    cells, finished, active = inputs["cells"], {}, {}
    order = [label for batch in inputs["batches"] for label in batch]
    assert set(order) == set(cells) and len(order) == len(cells)
    assert resume or not (directory / "PROGRESS.json").exists(), "Use --resume for an existing job"
    for label in order:
        marker = marker_path(directory, label)
        if marker.is_file():
            row = read(marker)
            verify_completed(row, label, cells[label])
            finished[label] = row
    progress(directory, order, finished, active, "RUNNING")
    next_report = awake() + HEARTBEAT
    try:
        for batch in inputs["batches"]:
            pending = iter(label for label in batch if label not in finished)
            while not stopped():
                while len(active) < workers and not stopped():
                    label = next(pending, None)
                    if label is None:
                        break
                    active[label] = Attempt(directory, label, cells[label], lock_fd)
                    progress(directory, order, finished, active, "RUNNING")
                if not active:
                    break
                for label, attempt in list(active.items()):
                    if attempt.poll() and not stopped():
                        child = attempt.child
                        if child and child.reason is None and child.proc.returncode in (
                                -signal.SIGTERM, -signal.SIGINT, -signal.SIGHUP, -signal.SIGKILL):
                            return 130
                        row = attempt.finish(marker_path(directory, label))
                        assert row.get("tie_clauses", 0) == 0
                        finished[label] = row
                        del active[label]
                        progress(directory, order, finished, active, "RUNNING")
                if awake() >= next_report:
                    progress(directory, order, finished, active, "RUNNING")
                    next_report = awake() + HEARTBEAT
                time.sleep(.25)
            if stopped():
                return 130
    finally:
        for attempt in active.values():
            attempt.terminate()
        if active or stopped():
            progress(directory, order, finished, {}, "INTERRUPTED")

    assert set(finished) == set(order)
    output_seal = sealed(directory, order, rehearsal)
    seal_path = directory / "OUTPUT_SEAL.json"
    if seal_path.exists():
        assert read(seal_path) == output_seal
    else:
        write(seal_path, output_seal)
    progress(directory, order, finished, {}, "SEALED")
    if stopped():
        return 130
    destination = directory / "RESULT.json"
    if not destination.is_file():
        child = Child(300, lambda _: [PYTHON, "-B", GRADER, *(["--rehearsal"] if rehearsal else [])],
                      directory / "grader.log", lock_fd=lock_fd)
        try:
            while not child.poll():
                if stopped():
                    return 130
                time.sleep(.25)
        finally:
            child.stop("interrupted")
            receipt = child.receipt()
            write(directory / "GRADER_RUN.json", receipt)
        if receipt["returncode"] or receipt["watchdog"]:
            raise RuntimeError("The grader did not finish; see GRADER_RUN.json")
    grade = read(destination)
    assert grade["output_seal"] == local_pin(seal_path)
    progress(directory, order, finished, {}, grade["status"])
    return int(grade["status"] == "INCOMPLETE")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--rehearsal", action="store_true")
    args = parser.parse_args()
    setup()
    free_disk()
    os.umask(0o077)
    workers = int(os.environ.get("LONGJOB_WORKERS", "2"))
    if workers not in (1, 2) or (not args.rehearsal and workers != 2):
        parser.error("The frozen gate requires LONGJOB_WORKERS=2; the rehearsal can use one")
    directory = BULK / "rehearsal" if args.rehearsal else BULK
    directory.mkdir(parents=True, exist_ok=True)
    stop_signal = None

    def stop(signum, _frame):
        nonlocal stop_signal
        stop_signal = signum

    for signum in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(signum, stop)
    with (directory / "RUN.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return run(directory, checked_inputs(args.rehearsal), workers, args.resume, lock.fileno(),
                   args.rehearsal, lambda: stop_signal is not None)


if __name__ == "__main__":
    raise SystemExit(main())
