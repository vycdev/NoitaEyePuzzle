"""Run the pinned W4 practice reader in checkpointed single-case CPU slices."""

import argparse
from contextlib import contextmanager
import ctypes
import fcntl
import os
from pathlib import Path
import signal
from time import sleep

from bw1829_prepare import ENGLISH, FINNISH, SHUFFLES, WORK, fixed_rows
from ft1578_runtime import Child, LIBPROC, ROOT, awake, environment, interruptible, pin, read, utc, verify, write

MAX_SLICE = 1800
PILOT_CPU = 900
LONG_TIMER_RESERVE = 6
JOB_BUDGET = {**dict.fromkeys(ENGLISH, 21600), **dict.fromkeys(SHUFFLES, 10800), FINNISH: 120}
TERMINAL = {"LEGAL_KEY", "PROVED_KEYLESS", "ERROR"}
ASSETS = WORK / "assets"


class LiveUsage(ctypes.Structure):
    # Darwin rusage_info_v0, queried only for the active owned child.
    _fields_ = [("uuid", ctypes.c_uint8 * 16)] + [
        (field, ctypes.c_uint64) for field in
        ("user", "system", "package_idle", "interrupts", "pageins", "wired",
         "resident", "physical", "started", "exited")]


def live_cpu(pid):
    usage = LiveUsage()
    if LIBPROC.proc_pid_rusage(pid, 0, ctypes.byref(usage)) == 0:
        return (usage.user + usage.system) / 1e9
    return 0.0


def relative(path):
    return str(path.relative_to(ROOT))


def grade(case, key):
    """Grade physical replay first, then compare against the opened plant."""
    packet = read(ROOT / case["packet"]["path"])
    if case.get("toy"):
        from fm1577_common import decrypt, encrypt
        from wr1784_rule import row_legal

        assert sorted(key["q"]) == list(range(packet["n"])) and len(key["T"]) == packet["a"]
        assert all(row_legal(row, x, packet["sites"], packet["n"]) for x, row in enumerate(key["T"]))
        assert all(key["q"][x] == glyph for x, glyph in packet["names"])
        assert all(key["T"][x] == row for x, row in packet["moves"])
        assert encrypt(key["plaintext"], key["q"], key["T"], packet["sites"]) == packet["ciphertext"]
        assert decrypt(packet["ciphertext"], key["q"], key["T"], packet["sites"]) == key["plaintext"]
        replay = dict(messages=len(packet["ciphertext"]), letters=sum(map(len, packet["ciphertext"])),
                      forward=True, backward=True, legal=True)
    else:
        from lw1780_layout import physical

        replay = physical(packet, key, frozen_law=False)
    if not case.get("answer"):
        return replay
    answer = read(ROOT / case["answer"]["path"])
    if not case.get("toy"):
        physical(packet, answer, frozen_law=False)
    residuals = [[m, i, expected, actual]
                 for m, (truth, found) in enumerate(zip(answer["plaintext"], key["plaintext"], strict=True))
                 for i, (expected, actual) in enumerate(zip(truth, found, strict=True)) if expected != actual]
    correct = replay["letters"] - len(residuals)
    return dict(replay, correct=correct, percent_correct=100 * correct / replay["letters"],
                ciphertext_equivalent=True, residuals=residuals, qualifies=correct * 100 >= replay["letters"] * 98)


def outcome(case, directory, timing):
    options = [directory / name for name in ("reader.json", "reader.fallback.json")]
    for path in options:
        result = read(path) or {}
        if result.get("status") in {"LEGAL_KEY", "PROVED_KEYLESS"}:
            certificate = grade(case, result["key"]) if result.get("key") else None
            assert (result["status"] == "LEGAL_KEY") == bool(certificate)
            return dict(verdict=result["status"], decision=pin(path), certificate=certificate)
    watchdog, rc = timing["watchdog"], timing["returncode"]
    log = (directory / "reader.log").read_text() if (directory / "reader.log").exists() else ""
    if watchdog == "memory" or rc == -signal.SIGKILL and "FOOTPRINT_ACTIVE" in log and not watchdog:
        verdict = "MEMORY_CAP"
    elif rc in {-signal.SIGPROF, -signal.SIGXCPU} or watchdog == "cpu":
        verdict = "CPU_CAP"
    elif watchdog in {"interrupted", "recovered_interruption"}:
        verdict = "INTERRUPTED"
    elif watchdog in {"time", "stage_deadline"} or rc == 0:
        verdict = "AWAKE_CAP"
    else:
        verdict = "ERROR"
    return dict(verdict=verdict, decision=None, certificate=None)


@contextmanager
def hold(directory):
    with (directory / "controller.lock").open("a") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield stream.fileno()


class CaseRun:
    def __init__(self, base, tag, spec, budget):
        self.tag, self.spec, self.budget = tag, spec, budget
        self.initial_rows = len(fixed_rows(read(ROOT / spec["packet"]["path"]),
                                           read(ROOT / spec["root"]["path"])))
        self.path = base / tag
        self.path.mkdir(parents=True, exist_ok=True)
        self.slices = []
        for directory in sorted(self.path.glob("slice-*")):
            receipt = read(directory / "RECEIPT.json")
            if receipt is None:
                active = read(directory / "ACTIVE.json") or {}
                sample = read(directory / "sample.json") or {}
                timing = dict(returncode=None, watchdog="recovered_interruption", reaped=False,
                              cpu_seconds=max(active.get("cpu_seconds", 0), sample.get("cpu_seconds", 0)),
                              peak_rss_bytes=active.get("peak_rss_bytes", 0), peak_sampled_threads=None)
                self.record(directory, timing)
            else:
                self.slices.append(receipt)
        self.child = None
        self.directory = None
        self.last_sample = -100

    @property
    def used(self):
        return sum(row["timing"]["cpu_seconds"] for row in self.slices)

    @property
    def latest(self):
        return self.slices[-1]["verdict"] if self.slices else "QUEUED"

    @property
    def timer_reserve(self):
        # Keep the measured Darwin timer and reap overhead inside long slices.
        return LONG_TIMER_RESERVE if self.budget > PILOT_CPU else 0.07

    @property
    def finished(self):
        reserve = 1 if self.budget <= PILOT_CPU else self.timer_reserve + 1
        return self.latest in TERMINAL or self.budget - self.used <= reserve

    def measure(self, timing=None):
        sample = read(self.directory / "sample.json") or {}
        journal_cpu = sample.get("cpu_seconds")
        return dict(sample, journal_cpu_seconds=journal_cpu,
                    cpu_seconds=(timing["cpu_seconds"] if timing else max(self.child.cpu or 0, journal_cpu or 0)),
                    peak_rss_bytes=(timing["peak_rss_bytes"] if timing else self.child.peak))

    def record(self, directory, timing):
        self.directory = directory
        baseline = read(directory / "BASELINE.json") or {}
        curve = (read(directory / "CURVE.json") or []) + [self.measure(timing)]
        entry = dict(slice=int(directory.name.rsplit("-", 1)[-1]), timing=timing, curve=curve,
                     started_from=baseline, **outcome(self.spec, directory, timing))
        write(directory / "RECEIPT.json", entry)
        self.slices.append(entry)
        self.directory = None
        return entry

    def start(self, deadline, lock):
        index = len(self.slices) + 1
        self.directory = directory = self.path / f"slice-{index:04d}"
        directory.mkdir()
        self.cpu_cap = min(MAX_SLICE, self.budget - self.used)
        guard_seconds = self.cpu_cap - self.timer_reserve
        # Allow the last CPU seconds even at less than full CPU utilization.
        end = min(awake() + 2 * self.cpu_cap + 30, deadline)
        journal = self.path / "journal.json"
        saved = read(journal) or {}
        write(directory / "BASELINE.json",
              dict(previous_verdict=self.latest, restart_after_memory=self.latest == "MEMORY_CAP",
                   candidate_restored=bool(saved.get("candidate")), cpu_budget=self.cpu_cap,
                   guard_cpu_seconds=guard_seconds,
                   proved_conflicts_restored=len(saved.get("proofs", {})),
                   suffix_explanations_restored=sum(map(len, saved.get("suffix", {}).values())),
                   fallback_phase=(saved.get("fallback") or {}).get("phase")))
        inputs = directory / "inputs.json"
        write(inputs, dict(menus=[str(ROOT / pin["path"]) for pin in self.spec["menus"]],
                           reader_cpu=self.cpu_cap))
        request = directory / "request.json"
        write(request, dict(**{k: self.spec[k]["path"] for k in ("packet", "root", "first")},
                            inputs=relative(inputs), assets=relative(ASSETS), deadline=end,
                            output=relative(directory / "reader.json"), parent=os.getpid(),
                            journal=relative(journal), sample=relative(directory / "sample.json"),
                            slice=index, toy=self.spec.get("toy", False)))
        self.last_sample = -100
        self.child = Child("bw1829_worker.py", ("launch", request, guard_seconds),
                           directory / "reader.log", end - awake(), lock_fd=lock)
        write(directory / "ACTIVE.json", dict(cpu_seconds=0, peak_rss_bytes=0, utc=utc()))

    def tick(self, deadline, stop=None):
        if stop is None and awake() >= deadline:
            stop = "stage_deadline"
        elif stop is None and self.child.cpu is not None and self.child.cpu >= self.cpu_cap:
            stop = "cpu"
        timing = self.child.poll(stop)
        if timing is not None:
            self.child = None
            self.record(self.directory, timing)
            return True
        self.child.cpu = max(self.child.cpu or 0, live_cpu(self.child.proc.pid))
        if awake() - self.last_sample >= 2:
            self.last_sample = awake()
            sample = self.measure()
            curve = read(self.directory / "CURVE.json") or []
            write(self.directory / "CURVE.json", [*curve, sample])
            write(self.directory / "ACTIVE.json", sample)
        return False

    def summary(self, compact=False):
        active = read(self.directory / "ACTIVE.json") if self.child else None
        last = active or (self.slices[-1]["curve"][-1] if self.slices else {})
        value = dict(cpu_used_seconds=self.used + (active or {}).get("cpu_seconds", 0),
                     verdict="RUNNING" if self.child else "BUDGET_CAP" if self.finished and self.latest not in TERMINAL
                     else self.latest, last_slice_verdict=self.latest, slices_finished=len(self.slices),
                     memory_caps=sum(row["verdict"] == "MEMORY_CAP" for row in self.slices),
                     memory_restarts=sum(row["started_from"].get("restart_after_memory", False) for row in self.slices),
                     initial_rows_fixed=self.initial_rows, rows_fixed=last.get("rows_fixed", self.initial_rows),
                     conflicts_learned=last.get("conflicts_learned", 0),
                     peak_rss_bytes=max([last.get("peak_rss_bytes", 0),
                                         *(row["timing"]["peak_rss_bytes"] for row in self.slices)]),
                     decision=self.slices[-1]["decision"] if self.slices else None,
                     certificate=self.slices[-1]["certificate"] if self.slices else None)
        if compact:
            return value
        return dict(value, slices=self.slices)


def run_suite(base, cases, budgets, workers, deadline=float("inf"), *,
              progress=None, result=None):
    base.mkdir(parents=True, exist_ok=True)
    progress = progress or base / "PROGRESS.json"
    result = result or base / "RESULT.json"
    with hold(base) as lock:
        runs = [CaseRun(base, tag, spec, budgets[tag]) for tag, spec in cases.items()]

        def publish():
            write(progress, dict(utc=utc(), workers=workers, order=list(cases),
                                 budgets_cpu=budgets, cases={run.tag: run.summary(True) for run in runs}))

        last = -100
        try:
            while awake() < deadline and not all(run.finished for run in runs):
                active = sum(run.child is not None for run in runs)
                for run in runs:
                    if active >= workers:
                        break
                    if run.child is None and not run.finished:
                        run.start(deadline, lock)
                        active += 1
                for run in runs:
                    if run.child is not None and run.tick(deadline):
                        active -= 1
                if awake() - last >= 12:
                    publish()
                    last = awake()
                if active:
                    sleep(.20)
        finally:
            stop = "interrupted" if awake() < deadline else "stage_deadline"
            cancelled = [(run, run.child.poll(stop)) for run in runs if run.child is not None]
            for run, timing in cancelled:
                run.child = None
                run.record(run.directory, timing)
            publish()
        final = dict(utc=utc(), workers=workers, order=list(cases), budgets_cpu=budgets,
                     complete=all(run.finished for run in runs),
                     cases={run.tag: run.summary() for run in runs})
        write(result, final)
        return final


def load_manifest():
    manifest = read(WORK / "MANIFEST.json")
    for spec in [manifest["freeze"], *manifest["code"], *manifest["assets"].values()]:
        verify(spec)
    for case in manifest["cases"].values():
        for field in ("packet", "root", "first", "answer"):
            if field in case:
                verify(case[field])
        for spec in case["menus"]:
            verify(spec)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resume", action="store_true", required=True)
    args = parser.parse_args()
    assert args.resume
    environment(WORK / "tmp")
    interruptible()
    workers = int(os.environ.get("LONGJOB_WORKERS", "1"))
    if workers not in (1, 2):
        raise ValueError("LONGJOB_WORKERS must be 1 or 2")
    manifest = load_manifest()
    rule = read(WORK / "GO.json")
    if not rule or not rule["go"]:
        raise RuntimeError("A frozen pilot GO is required to resume the long job")
    verify(rule["rule"])
    cases = {tag: manifest["cases"][tag] for tag in rule["order"]}
    if FINNISH in cases:
        control = read(WORK / "CONTROL.json")["finnish"]
        assert control["verdict"] == "LEGAL_KEY" and control["certificate"]["qualifies"]
        cases.pop(FINNISH)
    final = run_suite(WORK / "runs", cases, {tag: JOB_BUDGET[tag] for tag in cases}, workers,
                      progress=WORK / "PROGRESS.json", result=WORK / "RESULT.json")
    write(WORK / "RESULT.json", final | {"completed_finnish_control": control if FINNISH in rule["order"] else None})


if __name__ == "__main__":
    main()
