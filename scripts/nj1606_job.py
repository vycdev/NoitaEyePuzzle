"""Run and resume the frozen W4 and L1249 synthetic puzzle schedule."""

import argparse
from contextlib import suppress
import fcntl
from functools import partial
import os
import signal
from time import sleep, time

from ft1578_runtime import Child
from nj1606_common import (BULK, NAME, OUT, ROOT, WORK, awake, decode, grade, launch_resources,
                           pin, read, replay, setup, utc, verify, write)


CAP_OUTCOMES = {"TIME_CAP", "LOAD_CAP", "MEMORY_CAP"}
NORMAL_OUTCOMES = CAP_OUTCOMES | {"UNSAT", "CERTIFIED", "KEYED_SAT", "C1_ABSTAIN", "SKIPPED"}


def classify(unit, raw, timing, inputs, job):
    status = raw.get("status")
    row = dict(solver_status=status, timing=timing, initial_cnf=raw.get("initial_cnf"),
               conflicts=raw.get("sat", raw.get("stats", {})).get("conflicts"),
               certificate_cpu_seconds=raw.get("first_certificate_cpu_seconds"),
               prefix_key_models=raw.get("prefix_key_models"),
               unreadable_prefix_keys=raw.get("unreadable_prefix_keys"))
    if unit["kind"] == "keyed" and status == "SAT" and timing["returncode"] == 0 and not timing["watchdog"]:
        return row | dict(outcome="KEYED_SAT")

    candidates = raw.get("certificates", [])
    if raw.get("certificate"):
        candidates = [{"witness": raw["certificate"]}]
    if status in ("SOUNDNESS_ALARM", "REPLAY_ERROR") or raw.get("replay_rejections"):
        return row | dict(outcome="UNSOUND", reason=raw.get("diagnostic") or "Solver rejected its own replay")
    if candidates:
        if unit["kind"] == "null":
            return row | dict(outcome="UNSOUND", reason="A matched shuffle produced a certificate",
                              candidates=candidates)
        if timing["watchdog"] == "memory":
            return row | dict(outcome="MEMORY_CAP", reason="Candidate collection exceeded the RSS cap")
        if timing["watchdog"] == "threads":
            return row | dict(outcome="SOLVER_ERROR", reason="More than one child thread sampled")
        if timing["returncode"] and not timing["watchdog"]:
            return row | dict(outcome="SOLVER_ERROR")
        return row | grade_candidates(unit, inputs, candidates, job)

    cause = timing["watchdog"]
    if cause == "memory":
        outcome = "MEMORY_CAP"
    elif cause == "threads":
        outcome = "SOLVER_ERROR"
    elif timing["returncode"] and cause != "time":
        outcome = "SOLVER_ERROR"
    elif status in ("UNSAT", "UNSAT_ROOT", "EXHAUSTED"):
        outcome = "UNSAT"
    elif status in ("CAPPED", "TIME_CAP", "SEARCHING"):
        outcome = "TIME_CAP"
    elif cause == "time":
        outcome = "LOAD_CAP"
    else:
        outcome = "SOLVER_ERROR"
    if unit["kind"] == "keyed" and outcome == "UNSAT":
        outcome = "UNSOUND"
    if unit["kind"] == "plant" and outcome == "UNSAT":
        outcome = "UNSOUND"  # Every production plant passed planted-key SAT at this exact rung.
    return row | dict(outcome=outcome)


def grade_candidates(unit, inputs, candidates, job):
    from sc1409_replay_io import text_hash

    packet = read(ROOT / inputs["packet"]["path"])
    for entry in candidates:
        key = entry["witness"]
        derived = decode(packet, key)
        assert derived is not None and derived == key["plaintext"], "Independent forward replay differs"
        replay(packet, key, unit["law"])
        assert entry.get("text_sha256", text_hash(derived)) == text_hash(derived)
    index, scores = 0, None
    if len(candidates) > 1:
        from cl1466_engine import load_case
        from lr1434_score import Model, select

        case = load_case(ROOT / inputs["packet"]["path"])
        case.lm = str(ROOT / verify(job["assets"]["lm_en.bin"])["path"])
        case.source_model = str(ROOT / verify(job["assets"]["S_en.bin"])["path"])
        guards = read(ROOT / "results/guard38_1404_20261118/GUARD_THRESHOLDS.json")["cutoffs"]["worst_message"]
        choices, scores = select(Model(case), candidates, guards)
        index = choices["C1"]
    row = dict(candidate_count=len(candidates), candidate_scores=scores, selected_index=index,
               candidates=candidates)
    if index is None:
        return row | dict(outcome="C1_ABSTAIN", read=False)
    selected = candidates[index]["witness"]
    if "answer" not in inputs:
        return row | dict(outcome="CERTIFIED")
    truth = read(ROOT / verify(inputs["answer"])["path"])
    result = grade(packet, truth, selected, unit["law"])
    return row | dict(outcome="CERTIFIED", grade=result, read=result["correct"] >= job["read_min_correct"])


def kill_owned(pid):
    # This PID stays ours until wait4 reaps it. Popen.kill can reap on a lookup race.
    with suppress(ProcessLookupError):
        os.kill(pid, signal.SIGKILL)


def child_for(unit, inputs, out, cap, lock_fd):
    packet = ROOT / verify(inputs["packet"])["path"]
    optional = []
    if "root" in inputs:
        optional += ["--root", ROOT / verify(inputs["root"])["path"]]
    if unit["kind"] == "keyed":
        optional += ["--key", ROOT / verify(inputs["answer"])["path"]]
    optional += ["--collect", unit["collect"]]
    sample = launch_resources()
    child = Child("nj1606_worker.py",
                  lambda started: [unit["law"], packet, out, started, cap, os.getpid(), *optional],
                  out.with_suffix(".log"), cap, lock_fd)
    child.proc.kill = partial(kill_owned, child.proc.pid)
    return child, sample


class Job:
    def __init__(self, job, schedule, directory, workers, lock_fd, resume, cap):
        self.job = job
        self.schedule = schedule
        self.directory = directory
        self.workers = workers
        self.lock_fd = lock_fd
        self.active = {}
        self.stop = None
        self.path = directory / "CHECKPOINT.json"
        frozen = dict(job=pin(OUT / "JOB.json"), schedule=schedule, cap_awake_seconds=cap)
        prior = read(self.path)
        if prior and (not resume or prior["frozen"] != frozen):
            raise ValueError("Existing checkpoint requires --resume and the original inputs and schedule")
        now, wall = awake(), time()
        self.ledger = prior or dict(frozen=frozen, first_awake=now, first_wall=wall, first_utc=utc(),
                                    finished={}, attempts={}, invocations=[], peak_workers=0)
        elapsed_awake = now - self.ledger["first_awake"]
        elapsed_wall = max(0, wall - self.ledger["first_wall"])
        elapsed = elapsed_awake if abs(elapsed_awake - elapsed_wall) < 5 else elapsed_wall
        self.started = now - elapsed
        self.deadline = self.started + cap
        self.finished = self.ledger["finished"]
        self.attempts = self.ledger["attempts"]
        self.ledger["invocations"].append(dict(utc=utc(), workers=workers,
                                                skipped_finished=sorted(self.finished)))
        for entries in self.attempts.values():
            if entries[-1]["state"] == "running":
                entries[-1].update(state="interrupted", reason="Controller exited before reaping",
                                   lost_time_is_lower_bound=True,
                                   lost_awake_seconds=entries[-1].get("awake_seconds", 0))

    def signal(self, signum, _frame):
        self.stop = f"signal_{signum}"

    def pending(self, lane):
        busy = {unit["id"] for unit, *_ in self.active.values()}
        return [unit for unit in self.schedule[lane]
                if unit["id"] not in self.finished and unit["id"] not in busy]

    def miss_prerequisite(self, unit):
        if not unit["needs"]:
            return False
        name, expected = unit["needs"]
        actual = self.finished[name]
        if expected == "READ":
            return not actual.get("read")
        if expected == "REPLAYABLE":
            return not actual.get("candidate_count")
        return actual["outcome"] != expected

    def report(self, state):
        active = {}
        for lane, (unit, child, path, entry) in self.active.items():
            raw = read(path) or {}
            counters = raw.get("sat", raw.get("stats", {}))
            active[unit["id"]] = dict(lane=lane, attempt=entry["number"], pid=child.proc.pid,
                                     awake_seconds=round(child.elapsed, 3),
                                     cpu_seconds=raw.get("cpu_seconds", counters.get("cpu_s")),
                                     peak_rss_bytes=child.peak, peak_threads=child.peak_threads,
                                     solver_status=raw.get("status", "LOADING"),
                                     conflicts=counters.get("conflicts"),
                                     certificates=len(raw.get("certificates", [])) + int(bool(raw.get("certificate"))))
            entry.update(active[unit["id"]])
        progress = dict(utc=utc(), state=state, awake_seconds=round(awake()-self.started, 3),
                        workers=self.workers, peak_workers=self.ledger["peak_workers"], active=active,
                        finished={name: row["outcome"] for name, row in self.finished.items()},
                        best={name: row.get("grade", {}).get("correct") for name, row in self.finished.items()
                              if row.get("grade")},
                        pending=[[unit["id"] for unit in self.pending(lane)]
                                 for lane in range(len(self.schedule))])
        write(self.path, self.ledger)
        write(self.directory / "PROGRESS.json", progress)
        return progress

    def launch(self, lane, unit):
        name = unit["id"]
        previous = self.attempts.setdefault(name, [])
        base = self.directory / "units" / name
        base.mkdir(parents=True, exist_ok=True)
        number = previous[-1]["number"] + 1 if previous else 1
        attempt = base / f"attempt-{number:03d}"
        while attempt.exists():
            number += 1
            attempt = base / f"attempt-{number:03d}"
        cap = self.deadline - awake() - unit["reserve"]
        if unit["cap"] is not None:
            cap = min(cap, unit["cap"])
        if cap <= 2:
            self.finished[name] = dict(outcome="SKIPPED", reason="Job or lane time exhausted")
            return
        attempt.mkdir()
        output = attempt / "SNAPSHOT.json"
        child, sample = child_for(unit, self.job["inputs"][unit["input"]], output, cap, self.lock_fd)
        entry = dict(number=number, state="running", launch_resources=sample,
                     launched_utc=child.launched_utc, cap_awake_seconds=cap,
                     restart_of=previous[-1]["number"] if previous else None)
        previous.append(entry)
        self.active[lane] = unit, child, output, entry
        self.ledger["peak_workers"] = max(self.ledger["peak_workers"], len(self.active))
        self.report("running")
        print(f"{utc()} {name} attempt {number} started", flush=True)

    def finish(self, lane, timing, reason=None):
        unit, _, path, entry = self.active.pop(lane)
        snapshot = pin(path) if path.is_file() else None
        entry.update(timing, snapshot=snapshot)
        if reason:
            entry.update(state="interrupted", reason=reason,
                         lost_awake_seconds=timing["awake_seconds"], lost_time_is_lower_bound=False)
            return
        raw = read(path) or {}
        try:
            row = classify(unit, raw, timing, self.job["inputs"][unit["input"]], self.job)
        except (AssertionError, IndexError, KeyError, TypeError, ValueError) as error:
            row = dict(outcome="UNSOUND", reason=repr(error), timing=timing)
        except OSError as error:
            row = dict(outcome="SOLVER_ERROR", reason=repr(error), timing=timing)
        entry.update(state="finished", outcome=row["outcome"])
        self.finished[unit["id"]] = row | dict(attempt=entry["number"], snapshot=snapshot)
        print(f"{utc()} {unit['id']} {row['outcome']} ({timing['cpu_seconds']:.2f} CPU s)", flush=True)
        if row["outcome"] == "UNSOUND":
            self.stop = "unsound"

    def run(self, test_cut):
        heartbeat = awake()
        retry_launch = awake()
        error = None
        for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
            signal.signal(sig, self.signal)
        self.report("starting")
        try:
            while self.active or any(self.pending(lane) for lane in range(len(self.schedule))):
                for lane, (unit, child, path, _) in list(self.active.items()):
                    timing = child.poll("threads" if child.peak_threads > 1 else None)
                    if timing is not None:
                        self.finish(lane, timing)
                        self.report("running")
                    elif (test_cut is not None and unit["id"] == "w4-33-en" and
                          child.elapsed >= test_cut and path.is_file()):
                        self.stop = "resume_test_interruption"
                if awake() >= self.deadline and not self.stop:
                    self.stop = "job_cap"
                if self.stop:
                    break
                if awake() >= retry_launch:
                    for lane in range(len(self.schedule)):
                        queue = self.pending(lane)
                        if not queue or len(self.active) >= self.workers or lane in self.active:
                            continue
                        unit = queue[0]
                        if self.miss_prerequisite(unit):
                            self.finished[unit["id"]] = dict(outcome="SKIPPED", reason=unit["needs"])
                            self.report("running")
                            continue
                        try:
                            self.launch(lane, unit)
                        except OSError as blocked:
                            # A transient resource shortfall may clear while other lanes finish.
                            retry_launch = awake() + 15
                            print(f"{utc()} launch deferred: {blocked}", flush=True)
                            self.report("waiting_for_launch_capacity")
                            break
                if awake() >= heartbeat:
                    self.report("running")
                    heartbeat = awake() + self.job["heartbeat_seconds"]
                sleep(.2 if self.active else 1)
        except Exception as exc:
            self.stop, error = "controller_error", repr(exc)
        finally:
            for lane, (_, child, _, _) in list(self.active.items()):
                self.finish(lane, child.poll(self.stop or "interrupted"), self.stop or "interrupted")

        invalid = sorted(name for name, row in self.finished.items() if row["outcome"] not in NORMAL_OUTCOMES)
        status = {
            "job_cap": "CAPPED", "unsound": "UNSOUND", "controller_error": "ERROR",
        }.get(self.stop, "INTERRUPTED" if self.stop else "COMPLETE_WITH_ERRORS" if invalid else "COMPLETE")
        progress = self.report(status.lower())
        write(self.directory / "RESULT.json",
              dict(progress, name=NAME, status=status, finished=self.finished, stop=self.stop,
                   error=error, invalid_units=invalid,
                   invocations=self.ledger["invocations"], attempts=self.attempts))
        if status == "INTERRUPTED":
            return 130
        return int(status in ("UNSOUND", "ERROR", "COMPLETE_WITH_ERRORS"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--mode", choices=("production", "sanity", "sanity-retry", "resume-test", "pilot"), default="production")
    parser.add_argument("--test-cut-after", type=int)
    parser.add_argument("--deadline", type=float)
    args = parser.parse_args()
    if args.test_cut_after is not None and args.mode != "resume-test":
        parser.error("--test-cut-after is for the isolated resume test")
    workers = int(os.environ.get("LONGJOB_WORKERS", "2"))
    if workers not in (1, 2) or args.mode != "production" and workers != 1:
        parser.error("LONGJOB_WORKERS must be 1 or 2, and local tests require 1")
    directory = BULK if args.mode == "production" else BULK / args.mode
    setup(directory / "tmp")
    job = read(OUT / "JOB.json")
    for spec in job["source_pins"]:
        verify(spec)
    schedule = job["schedule"]
    cap = job["max_hours"] * 3600
    if args.mode in ("sanity", "sanity-retry"):
        schedule = job["sanity_schedule"]
        if args.mode == "sanity-retry":
            schedule = [[unit for unit in schedule[0] if unit["law"] == "L1249"]]
    elif args.mode == "pilot":
        schedule = job["pilot_schedule"]
        cap = job["pilot_total_awake_seconds"]
    elif args.mode == "resume-test":
        schedule = [job["schedule"][0][:2]]
    if args.deadline is not None:
        cap = min(cap, max(0, args.deadline - awake()))
    # A retry in the resume test reuses the exact cap frozen by its first invocation.
    prior = read(directory / "CHECKPOINT.json")
    if prior and args.resume:
        cap = prior["frozen"]["cap_awake_seconds"]
    promotion = job.get("promotion") if args.mode == "production" else None
    if promotion:
        schedule = [schedule[0], promotion["worker_b"]]
    with (directory / "RUN.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        controller = Job(job, schedule, directory, workers, lock.fileno(), args.resume, cap)
        return controller.run(args.test_cut_after)


if __name__ == "__main__":
    raise SystemExit(main())
