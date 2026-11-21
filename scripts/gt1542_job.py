"""Resume the frozen 391-letter puzzle gate, then run its separate grader."""
import argparse
import fcntl
from importlib.util import module_from_spec, spec_from_file_location
import os
from pathlib import Path
import signal
import subprocess
import time

from gt1542_runtime import (ARM, BULK, OUT, PLANTS, PYTHON, ROOT, RULE, SHUFFLES, SOLVER, WORK,
                            Child, awake, local_pin, setup, utc, verify_local, write)
from sc1409_replay_io import parse, read, verify

ENGINE = SOLVER / "scripts/kn25_1493_eager.py"
PLAN = OUT / "PLAN.md"
PANEL = OUT / "PANEL.json"
REHEARSAL = WORK / "rehearsal.json"
GRADER = ROOT / "scripts/gt1542_grade.py"
HEARTBEAT = 60
TERMINAL = {"CAPPED", "TEXT_LIMIT", "EXHAUSTED", "UNSAT", "UNSAT_ROOT"}


def git_show(revision, path):
    relative = path.relative_to(ROOT)
    return subprocess.check_output(["git", "show", f"{revision}:{relative}"], cwd=ROOT, timeout=15)


def inputs(rehearsal):
    if PLAN.read_bytes() != git_show("origin/main", PLAN):
        raise RuntimeError("PLAN.md has not reached origin/main")
    panel = read(PANEL)
    verify_local(panel["reservation"])
    protocol = read(verify_local(panel["protocol"]))
    assert protocol["arm"] == ARM and protocol["rule"] == RULE
    assert protocol["order"] == [*PLANTS, *SHUFFLES]
    assert PANEL.read_bytes() == git_show("origin/main", PANEL)
    pins = read(verify_local(protocol["pins"]))
    for spec in pins["copies"] + pins["selector"]:
        verify_local(spec)
    for spec in pins["runtime"]:
        verify(spec)
    if rehearsal:
        panel = read(REHEARSAL)
    order = panel.get("order", protocol["order"])
    cells = panel["cells"]
    assert set(order) == set(cells)
    assert all(cells[label]["kind"] in ("root", "shuffle") for label in order)
    if not rehearsal:
        assert order == [*PLANTS, *SHUFFLES]
        for label, expected_kind in zip(order, ["root"] * 4 + ["shuffle"] * 4, strict=True):
            assert cells[label]["kind"] == expected_kind
            assert cells[label]["cap"] == ARM[f"{expected_kind}_seconds"]
    for cell in cells.values():
        verify_local(cell["packet"])
        verify_local(cell["root"])
    return panel, order


def controller():
    # Frozen controller's independent replay, with the same C1 package and tables.
    spec = spec_from_file_location("gt1542_frozen_controller", WORK / "frozen/bg1535_run.py")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def next_attempt(folder):
    folder.mkdir(parents=True, exist_ok=True)
    prior = sorted(folder.glob("attempt-*"))
    if prior and not (prior[-1] / "EXIT.json").exists():
        # A hard stop left no exit record. The prior snapshot is never reused.
        write(prior[-1] / "EXIT.json", dict(status="ABANDONED", utc=utc()))
    path = folder / f"attempt-{len(prior) + 1:03d}"
    path.mkdir(mode=0o700)
    return path


class Attempt:
    def __init__(self, directory, label, cell, replay_certificate, lock_fd):
        self.label = label
        self.cell = cell
        self.replay_certificate = replay_certificate
        self.packet = verify_local(cell["packet"])
        self.root = verify_local(cell["root"])
        self.case = parse(self.packet)
        self.folder = next_attempt(directory / "cells" / label)
        self.raw_path = self.folder / "pool.json"
        self.raw = {}
        self.checked = []
        self.mtime = None
        self.first_cert = None
        self.first_seen = None
        self.cap = cell["cap"]
        self.child = Child(self.cap, self.command, self.folder / "worker.log", cwd=SOLVER, lock_fd=lock_fd)
        try:
            write(self.folder / "START.json", dict(label=label, cell=cell, launched_utc=self.child.launched_utc,
                                                   cap_seconds=self.cap, child_pid=self.child.proc.pid,
                                                   fresh_snapshot=not self.raw_path.exists()))
        except BaseException:
            self.child.stop("interrupted")
            raise

    def command(self, start):
        return [PYTHON, "-B", ENGINE, self.packet, self.root, self.raw_path,
                start + self.cap - ARM["engine_stop_margin_seconds"], ARM["max_texts"], start, ARM["name"]]

    def observe(self):
        if not self.raw_path.exists():
            return
        stamp = self.raw_path.stat().st_mtime_ns
        if stamp == self.mtime:
            return
        self.raw = read(self.raw_path)
        self.mtime = stamp
        rows = self.raw["certificates"]
        assert len(self.checked) <= len(rows) <= ARM["max_texts"]
        for candidate in rows[len(self.checked):]:
            self.replay_certificate(self.case, candidate)
            self.checked.append(candidate["text_sha256"])
            if self.first_cert is None:
                self.first_cert = self.raw["solver_startup_seconds"] + candidate["seconds"]
                self.first_seen = self.child.elapsed

    def poll(self):
        self.observe()
        cutoff = (self.first_cert + ARM["tail_seconds"]
                  if self.first_cert is not None and self.cell["kind"] == "root" else None)
        ended = self.child.poll(tail=cutoff)
        if ended:
            self.observe()
        return ended

    def progress(self):
        return dict(attempt=self.folder.name, elapsed_seconds=round(self.child.elapsed, 3),
                    first_certificate_seconds=self.first_cert, certificates=len(self.checked),
                    conflicts=self.raw.get("sat", {}).get("conflicts"))

    def terminate(self):
        self.child.stop("interrupted")
        write(self.folder / "EXIT.json", dict(status="INTERRUPTED", timing=self.child.receipt()))

    def finish(self, marker):
        import kn25_1493_grade as grades

        timing = self.child.receipt()
        terminal = timing["watchdog"] in {"time", "certificate_tail"} or (
            timing["watchdog"] is None and timing["returncode"] == 0 and self.raw.get("status") in TERMINAL)
        valid_pool = not self.raw or (self.raw["arm"] == ARM["name"] and not self.raw["replay_rejections"]
                                      and self.checked == [row["text_sha256"] for row in self.raw["certificates"]])
        complete = terminal and valid_pool
        raw = local_pin(self.raw_path) if self.raw_path.exists() else None
        row = dict(label=self.label, cell=self.cell, attempt=self.folder.name,
                   status="DONE" if complete else "ERROR", timing=timing, raw=raw,
                   solver_status=self.raw.get("status"), first_model_seconds=self.raw.get("first_model_seconds"),
                   first_certificate_seconds=self.first_cert, first_observed_seconds=self.first_seen,
                   certificates_replayed=len(self.checked), C1=None, admitted=0, readable=0)
        if complete and raw:
            grades.WORK = SOLVER
            cutoff = self.cap
            if self.cell["kind"] == "root" and self.first_cert is not None:
                cutoff = min(cutoff, self.first_cert + ARM["tail_seconds"])
            raw_absolute = dict(raw, path=str(verify_local(raw)))
            spec = {"packet": dict(self.cell["packet"], path=str(self.packet))}
            collection = dict(output=raw_absolute, timing=dict(timing, budget_seconds=cutoff))
            previous = Path.cwd()
            try:
                os.chdir(SOLVER)  # Resolve the frozen relative score-table names.
                pool, arms = grades.solution_pool(spec, {"eager": collection})
                choice, rule = grades.c1.choose_c1(pool, grades.c1.ranked(pool))
            finally:
                os.chdir(previous)
            row.update(admitted=len(pool.entries), cutoff_seconds=cutoff, C1_rule=rule,
                       readable=sum(ex["old4"] >= grades.FLOOR for ex in pool.entries), arm=arms["eager"])
            if choice:
                witness = self.folder / "C1.json"
                write(witness, choice["witness"])
                row["C1"] = dict(rank=choice["rank"], text_sha256=choice["text_sha256"],
                                 witness=local_pin(witness))
        write(self.folder / "EXIT.json", dict(status=row["status"], timing=timing))
        write(marker, row)
        return row


def marker_path(directory, label):
    return directory / "cells" / label / "COMPLETE.json"


def saved_cells(directory, cells):
    complete = {}
    for label, cell in cells.items():
        marker = marker_path(directory, label)
        if marker.is_file():
            row = read(marker)
            assert row["label"] == label and row["cell"] == cell and row["status"] in {"DONE", "ERROR"}
            if row["raw"]:
                verify_local(row["raw"])
            if row["C1"]:
                verify_local(row["C1"]["witness"])
            complete[label] = row
    return complete


def progress(directory, order, finished, active, status):
    write(directory / "PROGRESS.json", dict(utc=utc(), status=status,
          finished={label: {key: row[key] for key in ("attempt", "status", "first_certificate_seconds",
                                                     "admitted", "readable", "C1")}
                    for label, row in finished.items()},
          active={label: attempt.progress() for label, attempt in active.items()},
          remaining=[label for label in order if label not in finished and label not in active]))


def run(directory, panel, order, workers, resume, lock_fd, rehearsal, stopped):
    cells = panel["cells"]
    finished = saved_cells(directory, cells)
    assert resume or not (directory / "PROGRESS.json").exists(), "Use --resume for an existing job"
    replay_certificate = controller().verify_certificate
    active = {}
    next_report = 0.0
    stop_reason = False
    try:
        for kind in ("root", "shuffle"):
            pending = iter(label for label in order if cells[label]["kind"] == kind and label not in finished)
            while True:
                if stopped():
                    stop_reason = True
                    return 130
                while len(active) < workers and not stopped():
                    label = next(pending, None)
                    if label is None:
                        break
                    active[label] = Attempt(directory, label, cells[label], replay_certificate, lock_fd)
                    progress(directory, order, finished, active, "RUNNING")
                if not active:
                    if stopped():
                        stop_reason = True
                        return 130
                    break
                for label, attempt in list(active.items()):
                    if attempt.poll():
                        worker = attempt.child
                        if worker.reason is None and worker.proc.returncode in (
                            -signal.SIGTERM, -signal.SIGINT, -signal.SIGHUP, -signal.SIGKILL,
                        ):
                            stop_reason = True
                            return 130
                        finished[label] = attempt.finish(marker_path(directory, label))
                        del active[label]
                        progress(directory, order, finished, active, "RUNNING")
                if awake() >= next_report:
                    progress(directory, order, finished, active, "RUNNING")
                    next_report = awake() + HEARTBEAT
                time.sleep(.2)
    finally:
        for attempt in active.values():
            attempt.terminate()
        if active or stop_reason:
            progress(directory, order, finished, {}, "INTERRUPTED" if stop_reason else "ERROR")

    assert set(finished) == set(order)
    frozen = dict(order=order, completed={label: local_pin(marker_path(directory, label)) for label in order},
                  panel=local_pin(REHEARSAL if rehearsal else PANEL), plan=local_pin(PLAN))
    seal = directory / "OUTPUT_SEAL.json"
    if seal.exists():
        assert read(seal) == frozen
    else:
        write(seal, frozen)
    progress(directory, order, finished, {}, "SEALED")
    if stopped():
        return 130
    result = directory / "RESULT.json"
    if result.is_file():
        grade = read(result)
        assert grade["output_seal"] == local_pin(seal)
        progress(directory, order, finished, {}, grade["status"])
        return int(grade["status"] == "INCOMPLETE")
    child = Child(120, lambda _: [PYTHON, "-B", GRADER, directory, *(["--rehearsal"] if rehearsal else [])],
                  directory / "grader.log", lock_fd=lock_fd)
    try:
        while not child.poll():
            if stopped():
                child.stop("interrupted")
                return 130
            time.sleep(.2)
        receipt = child.receipt()
        write(directory / "GRADER_RUN.json", receipt)
        if receipt["returncode"] != 0 or receipt["watchdog"]:
            raise RuntimeError("The grader did not finish; see GRADER_RUN.json")
    finally:
        child.stop("interrupted")
    grade = read(directory / "RESULT.json")
    progress(directory, order, finished, {}, grade["status"])
    print(f"{grade['status']} · {grade['hits']} passing · {grade['wrong_picks']} wrong picks", flush=True)
    return int(grade["status"] == "INCOMPLETE")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--rehearsal", action="store_true")
    args = parser.parse_args()
    setup()
    os.umask(0o077)
    workers = int(os.environ.get("LONGJOB_WORKERS", "1"))
    if not 1 <= workers <= (1 if args.rehearsal else 2):
        parser.error("LONGJOB_WORKERS must be 1 for rehearsal or 1–2 for the gate")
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
        panel, order = inputs(args.rehearsal)
        return run(directory, panel, order, workers, args.resume, lock.fileno(), args.rehearsal,
                   lambda: stop_signal is not None)


if __name__ == "__main__":
    raise SystemExit(main())
