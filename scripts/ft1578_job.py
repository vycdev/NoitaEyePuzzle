"""Run the frozen whole-text Noita puzzle schedule and resume finished units."""
import argparse
from collections import deque
from dataclasses import asdict, dataclass
import fcntl
import os
import signal
import time

from ft1578_runtime import (BULK, NAME, OUT, ROOT, STAGED, WORK, Child, awake,
                            environment, free_disk, pin, read, utc, verify, write)

HOUR = 3600
JOB_CAP = 48 * HOUR
HEARTBEAT = 60
PILOT_INTERRUPT_AT = 15
PILOT_INTERRUPT_UNIT = "29-en-null"


@dataclass(frozen=True)
class Unit:
    name: str
    encoder: str
    cap: int

    @property
    def null(self):
        return self.name.endswith("-null")


LONG = (
    (Unit("43-en-full", "stock", 10*HOUR), Unit("43-fi-null", "stock", 2*HOUR),
     Unit("83-fi-full", "compact", 30*HOUR)),
    (Unit("57-fi-full", "compact", 14*HOUR), Unit("57-en-full", "compact", 30*HOUR)),
)
PILOT = (
    (Unit("29-en-full", "stock", 600), Unit("29-en-null", "stock", 600)),
    (Unit("57-fi-full", "compact", 120), Unit("83-fi-full", "compact", 120)),
)


def grade_certificate(unit, cert, spec):
    """Read the evaluator file only after the caller has reaped the solver child."""
    from cl1466_engine import load_case
    from nm1399_run import physical
    from sc1409_replay_io import text_hash

    case = load_case(ROOT / spec["packet"]["path"])
    key, text = cert["witness"], cert["witness"]["plaintext"]
    physical(case.packet(), key, text, case.names, case.moves)
    assert text_hash(text) == cert["text_sha256"] and sum(map(len, text)) == 1027
    row = dict(exact_messages=9, text_sha256=cert["text_sha256"])
    if unit.null:
        return row
    assert text == case.crib, "Whole-text certificate differs from supplied letters"
    answer = spec["answer"]
    verify(answer)
    truth = read(ROOT / answer["path"])
    assert truth["plaintext"] == text, "Evaluator and supplied practice text differ"
    physical(case.packet(), truth, truth["plaintext"], case.names, case.moves)
    row.update(exact_text=True, correct=1027, total=1027,
               exact_reset_names=sum(a == b for a, b in zip(key["q"], truth["q"], strict=True)),
               reset_names=case.n, exact_move_rows=sum(a == b for a, b in zip(key["T"], truth["T"], strict=True)),
               move_rows=case.a,
               exact_move_entries=sum(a == b for row, reference in zip(key["T"], truth["T"], strict=True)
                                      for a, b in zip(row, reference, strict=True)),
               move_entries=case.a*case.n)
    return row


def summarize(unit, timing, raw, spec):
    seen = raw.get("certificates", [])
    row = dict(unit=asdict(unit), timing=timing, certificates=[],
               solver_status=raw.get("status"), snapshot_elapsed_awake_seconds=raw.get("elapsed"),
               conflicts=raw.get("sat", {}).get("conflicts"), load_cnf=raw.get("initial_cnf"),
               load_rss_bytes=raw.get("initial_peak_rss_bytes"),
               load_awake_seconds=(raw["build_and_root_seconds"] + raw["solver_startup_seconds"]
                                   if raw else None))
    try:
        for cert in seen:
            grade = grade_certificate(unit, cert, spec)
            grade.update(awake_seconds=cert["seconds"] + raw["solver_startup_seconds"],
                         cpu_seconds=raw["first_certificate_cpu_seconds"])
            row["certificates"].append(grade)
    except (AssertionError, ValueError, OSError, KeyError) as error:
        return dict(row, outcome="REPLAY_ERROR", error=repr(error))
    cause = timing["watchdog"]
    if unit.null and seen:
        outcome = "NULL_CERTIFICATE"
    elif cause == "memory":
        outcome = "MEMORY_WATCHDOG"
    elif raw.get("replay_rejections") or (timing["returncode"] and cause != "time"):
        outcome = "SOLVER_ERROR"
    elif seen:
        outcome = "CERTIFIED"
    elif raw.get("status") in ("UNSAT", "UNSAT_ROOT", "EXHAUSTED"):
        outcome = "UNSAT"
    elif raw.get("status") == "CAPPED":
        outcome = "TIME_CAP"
    elif cause == "time":
        outcome = "LOAD_TIMEOUT"
    else:
        outcome = "SOLVER_ERROR"
    return dict(row, outcome=outcome)


class Job:
    def __init__(self, directory, schedule, manifest, workers, lock_fd, resume, cap):
        self.directory = directory
        self.lock_fd = lock_fd
        self.schedule = schedule
        self.manifest = manifest
        self.workers = workers
        self.active = {}
        self.stop = None
        self.ledger_path = directory / "LEDGER.json"
        frozen = dict(schedule=[[asdict(unit) for unit in lane] for lane in schedule],
                      input_manifest=pin(OUT / "INPUTS.json"), cap_awake_seconds=cap)
        existing = read(self.ledger_path)
        if existing is not None and (not resume or existing["frozen"] != frozen):
            raise ValueError("The existing ledger requires --resume and the original schedule and inputs")
        now = time.time()
        self.ledger = existing or dict(frozen=frozen, first_utc=utc(), first_awake=awake(),
                                       first_wall=now, finished={}, attempts={}, invocations=[],
                                       peak_workers=0)
        elapsed_wall = max(0, now - self.ledger["first_wall"])
        first_awake = self.ledger["first_awake"]
        elapsed_awake = awake() - first_awake
        # The runner also enforces a wall deadline. Within the same boot use
        # awake time, and after a reboot conservatively charge elapsed wall time.
        elapsed = elapsed_awake if abs(elapsed_awake-elapsed_wall) < 5 else elapsed_wall
        self.started = awake() - elapsed
        self.deadline = self.started + cap
        self.lanes = [deque(unit for unit in lane if unit.name not in self.ledger["finished"])
                      for lane in schedule]
        skipped = sorted(self.ledger["finished"])
        self.ledger["invocations"].append(dict(utc=utc(), workers=workers, skipped_finished=skipped))
        if skipped:
            print("Skipping finished:", ", ".join(skipped), flush=True)
        for rows in self.ledger["attempts"].values():
            if rows[-1]["state"] == "running":
                entry = rows[-1]
                entry.update(state="interrupted", reason="controller exited without a reap receipt",
                             lost_awake_seconds=entry["awake_seconds"],
                             lost_time_is_lower_bound=True, reaped=None)
        self.report("starting")

    def signal(self, signum, _frame):
        self.stop = f"signal_{signum}"

    def launch(self, lane, unit):
        spec = self.manifest[unit.name]
        packet, root = (verify(spec[k])["path"] for k in ("packet", "root"))
        attempts = self.ledger["attempts"].setdefault(unit.name, [])
        previous = attempts[-1] if attempts else None
        folder = self.directory / "units" / unit.name
        folder.mkdir(parents=True, exist_ok=True)
        # A machine stop between mkdir and the ledger write can leave an
        # unrecorded directory. Never overwrite a snapshot from any attempt.
        number = len(attempts)+1
        while (folder / f"attempt-{number:03d}").exists():
            number += 1
        attempt = folder / f"attempt-{number:03d}"
        attempt.mkdir()
        output = attempt / "SNAPSHOT.json"
        child = Child("ft1578_worker.py",
                      lambda launched: ("solve", unit.encoder, ROOT / packet, ROOT / root,
                                        output, unit.cap, launched, os.getpid()),
                      attempt / "child.log", unit.cap, self.lock_fd)
        entry = dict(number=number, state="running", pid=child.proc.pid,
                     launched_utc=child.launched_utc, cap_awake_seconds=unit.cap,
                     restart_of=None if previous is None else previous["number"],
                     previous_lost_awake_seconds=None if previous is None else previous["lost_awake_seconds"])
        attempts.append(entry)
        self.active[lane] = (unit, child, output, entry)
        self.lanes[lane].popleft()
        self.ledger["peak_workers"] = max(self.ledger["peak_workers"], len(self.active))
        print(f"{utc()} {unit.name}: attempt {number} started with {unit.cap}s", flush=True)
        self.report("running")

    def finish(self, lane, timing, reason=None):
        unit, _, path, entry = self.active.pop(lane)
        raw = read(path) or {}
        snapshot = pin(path) if path.is_file() else None
        entry.update(timing, snapshot=snapshot)
        if reason is not None:
            entry.update(state="interrupted", reason=reason, lost_awake_seconds=timing["awake_seconds"],
                         lost_time_is_lower_bound=False)
        else:
            row = summarize(unit, timing, raw, self.manifest[unit.name])
            row.update(snapshot=snapshot, attempt=entry["number"])
            entry.update(state="finished", outcome=row["outcome"])
            self.ledger["finished"][unit.name] = row
            print(f"{utc()} {unit.name}: {row['outcome']} after {timing['awake_seconds']:.2f}s",
                  flush=True)
        self.report("running")

    def report(self, state):
        active = {}
        for lane, (unit, child, path, entry) in self.active.items():
            raw = read(path) or {}
            progress = dict(unit=unit.name, encoder=unit.encoder, lane="AB"[lane],
                            attempt=entry["number"], state="searching" if raw else "loading",
                            pid=child.proc.pid, awake_seconds=round(child.elapsed, 6),
                            cpu_seconds=child.cpu if child.cpu is not None else raw.get("cpu_seconds"),
                            conflicts=raw.get("sat", {}).get("conflicts"),
                            rss_bytes=child.rss or raw.get("peak_rss_bytes"),
                            peak_rss_bytes=child.peak, sampled_peak_threads=child.peak_threads)
            entry.update({k: progress[k] for k in ("awake_seconds", "cpu_seconds", "conflicts",
                                                  "rss_bytes", "peak_rss_bytes")})
            active[unit.name] = progress
        finished = {label: row["outcome"] for label, row in self.ledger["finished"].items()}
        pending = [[unit.name for unit in lane] for lane in self.lanes]
        progress = dict(utc=utc(), state=state, awake_seconds=round(awake()-self.started, 6),
                        workers=self.workers, peak_workers=self.ledger["peak_workers"],
                        finished=finished, active=active, pending=pending)
        write(self.ledger_path, self.ledger)
        write(self.directory / "PROGRESS.json", progress)
        return progress

    def run(self, pilot_interrupt):
        heartbeat = awake() + HEARTBEAT
        error = None
        for sig in (signal.SIGINT, signal.SIGTERM):
            signal.signal(sig, self.signal)
        try:
            while self.active or any(self.lanes):
                for lane, (_, child, _, _) in list(self.active.items()):
                    timing = child.poll()
                    if timing is not None:
                        self.finish(lane, timing)
                if pilot_interrupt and any(unit.name == PILOT_INTERRUPT_UNIT and path.is_file()
                                           and child.elapsed >= PILOT_INTERRUPT_AT
                                           for unit, child, path, _ in self.active.values()):
                    self.stop = "pilot_child_interruption"
                if not self.stop and awake() >= self.deadline:
                    self.stop = "job_cap"
                if self.stop:
                    break
                for lane, units in enumerate(self.lanes):
                    if units and lane not in self.active and len(self.active) < self.workers:
                        self.launch(lane, units[0])
                if awake() >= heartbeat:
                    self.report("running")
                    heartbeat = awake() + HEARTBEAT
                if self.active:
                    time.sleep(.20)
        except Exception as exc:
            self.stop = "controller_error"
            error = repr(exc)
            print(error, flush=True)
        finally:
            receipts = {lane: child.poll(self.stop or "interrupted")
                        for lane, (_, child, _, _) in self.active.items()}
            for lane, receipt in receipts.items():
                self.finish(lane, receipt, self.stop or "interrupted")
        finished = self.ledger["finished"]
        invalid = sorted(name for name, row in finished.items()
                         if row["outcome"] not in ("CERTIFIED", "TIME_CAP", "UNSAT")
                         or (row["outcome"] == "UNSAT" and not name.endswith("-null")))
        state = "CAPPED" if self.stop == "job_cap" else (
            "ERROR" if error else "INTERRUPTED" if self.stop else
            "COMPLETE_WITH_ERRORS" if invalid else "COMPLETE")
        progress = self.report(state.lower())
        write(self.directory / "RESULT.json",
              dict(progress, name=NAME, status=state, finished=finished, stop=self.stop, error=error,
                   invalid_units=invalid, invocations=self.ledger["invocations"],
                   attempts=self.ledger["attempts"]))
        if self.stop == "pilot_child_interruption" or (self.stop or "").startswith("signal_"):
            return 130
        return int(state in ("ERROR", "COMPLETE_WITH_ERRORS"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--pilot-interrupt", action="store_true")
    args = parser.parse_args()
    if args.pilot_interrupt and (not args.pilot or args.resume):
        parser.error("--pilot-interrupt is for the first pilot invocation")
    workers = int(os.environ.get("LONGJOB_WORKERS", "2"))
    if workers not in (1, 2):
        parser.error("LONGJOB_WORKERS must be 1 or 2")
    directory = WORK / "pilot" if args.pilot else BULK
    environment(directory / "tmp")
    free_disk()
    manifest = read(OUT / "INPUTS.json")
    for spec in manifest["source_code"]:
        verify(spec)
    for spec in manifest["job_freeze"]:
        verify(spec)
    with (directory / "RUN.lock").open("a") as lock:
        # Children inherit this descriptor. A restarter cannot overlap an
        # orphaned solver while it shuts itself down after losing its parent.
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        job = Job(directory, PILOT if args.pilot else LONG, manifest["units"], workers,
                  lock.fileno(), args.resume, 2400 if args.pilot else JOB_CAP)
        return job.run(args.pilot_interrupt)


if __name__ == "__main__":
    raise SystemExit(main())
