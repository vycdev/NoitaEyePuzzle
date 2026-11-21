"""Resume the core-tied 360-letter Noita gate and grade only the sealed output."""
import argparse
import fcntl
import os
from pathlib import Path
import signal
import time
from unittest.mock import patch

from cg1551_pins import PINS, revision_bytes
from cg1551_prepare import COHORT, PROTOCOL, REHEARSAL
from cg1551_runtime import (ARM, BULK, OUT, PLANTS, PYTHON, ROOT, RULE, SHUFFLES, SOLVER,
                            Child, awake, local_pin, setup, utc, verify_local, write)
from sc1409_replay_io import read

PLAN = OUT / "PLAN.md"
ENGINE = SOLVER / "scripts/cg1551_worker.py"
GRADER = ROOT / "scripts/cg1551_grade.py"
HEARTBEAT = 60
TERMINAL = {"CAPPED", "TEXT_LIMIT", "EXHAUSTED", "UNSAT", "UNSAT_ROOT"}


def checked_inputs(rehearsal):
    for path in (PLAN, COHORT, PROTOCOL, PINS):
        assert path.read_bytes() == revision_bytes("origin/main", path), path
    protocol, cohort = read(PROTOCOL), read(COHORT)
    assert protocol["arm"] == ARM and protocol["rule"] == RULE
    assert local_pin(PROTOCOL) == cohort["protocol"] and local_pin(PINS) == protocol["pins"]
    assert protocol["order"] == cohort["order"] == [*PLANTS, *SHUFFLES]
    pins = read(PINS)
    for spec in pins["frozen"] + pins["solver_export"]:
        verify_local(spec)
    assert pins["seed"] == ARM["seed"] and pins["core_ties"]["sha256"] == local_pin(SOLVER / "CORE_TIES.json")["sha256"]
    panel = read(REHEARSAL) if rehearsal else cohort
    order, cells = panel["order"], panel["cells"]
    assert set(order) == set(cells) and len(order) == len(cells)
    if rehearsal:
        assert order == ["opened-en0", "opened-shuffle"] and all(c["cap"] == 600 for c in cells.values())
    else:
        practice = OUT / "STAGE3.json"
        assert practice.read_bytes() == revision_bytes("origin/main", practice)
        tested = read(practice)
        assert tested["status"] == "PASS" and tested["planted_correct"] >= RULE["min_correct"]
        verify_local(tested["retained"])
        for label, kind in zip(order, ["root"] * 4 + ["shuffle"] * 4, strict=True):
            assert cells[label]["kind"] == kind and cells[label]["cap"] == ARM[f"{kind}_seconds"]
    for cell in cells.values():
        for field in ("packet", "root"):
            verify_local(cell[field])
    return panel, order


def next_attempt(folder, cap):
    folder.mkdir(parents=True, exist_ok=True)
    charged = 0.0
    prior = sorted(folder.glob("attempt-*"))
    for path in prior:
        marker = path / "EXIT.json"
        if not marker.exists():
            # Charge up to one heartbeat past the last durable running observation.
            # A completed cell always has its separate, immutable COMPLETE marker.
            clock = path / "RUNNING.json"
            last = read(clock)["elapsed_seconds"] if clock.exists() else 0
            budget = read(path / "START.json")["remaining_cap"] if (path / "START.json").exists() else cap
            write(marker, dict(status="ABANDONED", utc=utc(), charged_seconds=min(budget, last + HEARTBEAT)))
        row = read(marker)
        charged += row.get("charged_seconds", row.get("timing", {}).get("awake_seconds", 0))
    path = folder / f"attempt-{len(prior) + 1:03d}"
    path.mkdir(mode=0o700)
    return path, min(charged, cap)


class Attempt:
    def __init__(self, directory, label, cell, lock_fd):
        self.label, self.cell = label, cell
        self.packet, self.root = (verify_local(cell[name]) for name in ("packet", "root"))
        self.folder, self.charged = next_attempt(directory / "cells" / label, cell["cap"])
        self.cap = cell["cap"] - self.charged
        self.raw_path = self.folder / "outputs/pool.json"
        self.raw_path.parent.mkdir()
        (self.folder / "certificates").mkdir()
        (self.folder / "assets").symlink_to(SOLVER / "assets", target_is_directory=True)
        self.raw, self.mtime = {}, None
        self.child = None
        if self.cap > ARM["engine_stop_margin_seconds"]:
            self.child = Child(self.cap, self.command, self.folder / "worker.log", cwd=SOLVER, lock_fd=lock_fd)
        try:
            write(self.folder / "START.json", dict(label=label, original_cap=cell["cap"], charged=self.charged,
                  remaining_cap=self.cap, launched_utc=self.child.launched_utc if self.child else utc(),
                  child_pid=self.child.proc.pid if self.child else None))
        except BaseException:
            self.terminate()
            raise

    def command(self, start):
        return [PYTHON, "-B", ENGINE, self.packet, self.root, self.raw_path,
                start + self.cap - ARM["engine_stop_margin_seconds"], start, SOLVER / "CORE_TIES.json"]

    def observe(self):
        if not self.raw_path.exists():
            return
        stamp = self.raw_path.stat().st_mtime_ns
        if stamp != self.mtime:
            self.raw, self.mtime = read(self.raw_path), stamp

    def poll(self):
        if self.child is None:
            return True
        ended = self.child.poll()
        if ended:
            self.observe()
        return ended

    def progress(self):
        self.observe()
        certs = self.raw.get("certificates", [])
        first = self.raw["solver_startup_seconds"] + certs[0]["seconds"] if certs else None
        row = dict(attempt=self.folder.name, elapsed_seconds=round(self.child.elapsed, 3) if self.child else 0,
                   charged_prior_seconds=self.charged, first_certificate_seconds=first,
                   certificates=len(certs), conflicts=self.raw.get("sat", {}).get("conflicts"))
        write(self.folder / "RUNNING.json", row)
        return row

    def terminate(self):
        if self.child is not None:
            self.child.stop("interrupted")
            write(self.folder / "EXIT.json", dict(status="INTERRUPTED", timing=self.child.receipt()))

    def finish(self, marker):
        import ag1539_grade as grade
        from ct1544_worker import matches
        from tc1549_worker import local_case
        import tc1549_worker

        timing = (self.child.receipt() if self.child else
                  dict(reaped=True, returncode=None, watchdog="time", budget_seconds=self.cap, awake_seconds=0))
        terminal = timing["watchdog"] == "time" or (
            timing["watchdog"] is None and timing["returncode"] == 0 and self.raw.get("status") in TERMINAL)
        complete = terminal and (not self.raw or (
            self.raw["arm"] == ARM["name"] and not self.raw["replay_rejections"]))
        row = dict(label=self.label, cell=self.cell, attempt=self.folder.name,
                   status="DONE" if complete else "ERROR", timing=timing, raw=None, C1=None,
                   solver_status=self.raw.get("status"), first_certificate_seconds=None,
                   admitted=0, readable=0, charged_prior_seconds=self.charged)
        if self.raw:
            row["raw"] = local_pin(self.raw_path)
        if complete and self.raw:
            groups = read(SOLVER / "CORE_TIES.json")["nonsingleton_classes"]
            with (patch.object(grade, "WORK", self.folder), patch.object(grade, "packet", lambda _: self.packet),
                  patch.object(grade, "load_case", local_case), patch.object(tc1549_worker, "WORK", SOLVER)):
                stats, pool, choice = grade.select("pool", self.label, grade.EAGER, timing)
            assert all(matches(entry["witness"]["plaintext"], groups) for entry in pool)
            first = stats["first_certificate_seconds"]
            row.update(admitted=len(pool), readable=stats["readable_pool"], C1_rule=stats["C1_rule"],
                       first_certificate_seconds=first,
                       first_certificate_including_prior_seconds=None if first is None else self.charged + first,
                       admitted_pool=local_pin(Path(stats["certificate_file"]["path"])))
            if choice:
                path = self.folder / "C1.json"
                write(path, choice["witness"])
                row["C1"] = dict(rank=choice["rank"], text_sha256=choice["text_sha256"], witness=local_pin(path))
        # Commit the complete receipt before the auxiliary exit marker. A restart
        # may rerun an incomplete cell, but a committed receipt is never rerun.
        write(marker, row)
        write(self.folder / "EXIT.json", dict(status=row["status"], timing=timing))
        return row


def marker_path(directory, label):
    return directory / "cells" / label / "COMPLETE.json"


def verify_completed(row, label, cell):
    assert row["label"] == label and row["cell"] == cell and row["status"] in {"DONE", "ERROR"}
    assert row["timing"]["reaped"]
    if row["raw"]:
        verify_local(row["raw"])
    if row.get("admitted_pool"):
        verify_local(row["admitted_pool"])
    if row["C1"]:
        verify_local(row["C1"]["witness"])


def progress(directory, order, finished, active, status):
    write(directory / "PROGRESS.json", dict(utc=utc(), status=status,
          finished={label: {key: row[key] for key in ("attempt", "status", "first_certificate_seconds",
                                                     "admitted", "readable", "C1")}
                    for label, row in finished.items()},
          active={label: attempt.progress() for label, attempt in active.items()},
          remaining=[label for label in order if label not in finished and label not in active]))


def run(directory, panel, order, workers, resume, lock_fd, rehearsal, stopped):
    cells, finished, active = panel["cells"], {}, {}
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
        for kind in ("root", "shuffle"):
            pending = iter(label for label in order if cells[label]["kind"] == kind and label not in finished)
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
                        finished[label] = attempt.finish(marker_path(directory, label))
                        del active[label]
                        progress(directory, order, finished, active, "RUNNING")
                if awake() >= next_report:
                    progress(directory, order, finished, active, "RUNNING")
                    next_report = awake() + HEARTBEAT
                time.sleep(.25)
            if stopped():
                return 130
    finally:
        if active:
            for attempt in active.values():
                attempt.terminate()
            progress(directory, order, finished, {}, "INTERRUPTED" if stopped() else "ERROR")
        elif stopped():
            progress(directory, order, finished, {}, "INTERRUPTED")

    assert set(finished) == set(order)
    frozen = dict(order=order, completed={label: local_pin(marker_path(directory, label)) for label in order},
                  panel=local_pin(REHEARSAL if rehearsal else COHORT), plan=local_pin(PLAN),
                  protocol=local_pin(PROTOCOL))
    seal = directory / "OUTPUT_SEAL.json"
    if seal.exists():
        assert read(seal) == frozen
    else:
        write(seal, frozen)
    progress(directory, order, finished, {}, "SEALED")
    if stopped():
        return 130
    destination = directory / "RESULT.json"
    if not destination.is_file():
        child = Child(300, lambda _: [PYTHON, "-B", GRADER, directory, *(["--rehearsal"] if rehearsal else [])],
                      directory / "grader.log", lock_fd=lock_fd)
        try:
            while not child.poll():
                if stopped():
                    return 130
                time.sleep(.25)
            receipt = child.receipt()
            write(directory / "GRADER_RUN.json", receipt)
            if receipt["returncode"] != 0 or receipt["watchdog"]:
                raise RuntimeError("The grader did not finish; see GRADER_RUN.json")
        finally:
            child.stop("interrupted")
    grade = read(destination)
    assert grade["output_seal"] == local_pin(seal)
    progress(directory, order, finished, {}, grade["status"])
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
        panel, order = checked_inputs(args.rehearsal)
        return run(directory, panel, order, workers, args.resume, lock.fileno(), args.rehearsal,
                   lambda: stop_signal is not None)


if __name__ == "__main__":
    raise SystemExit(main())
