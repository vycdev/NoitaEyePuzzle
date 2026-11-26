"""Owned single-thread workers and awake checkpoints for the W6 puzzle."""

import ctypes
import os
import signal
import subprocess
import sys
from time import sleep

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, task_info, utc, verify, write

WORK = ROOT / "generated/pair6_1857"
OUT = ROOT / "results/pair6_1857_20261126"
LIMIT = 5 << 30
PYTHON = "/Users/vycdev/eyeloop/venv/bin/python"
TAGS = ("w6-en", "w6-fi", "dev-en", "dev-fi")
SHUFFLES = (("w6-en-shuffle", "8"), ("w6-en-shuffle", "all"), ("w6-fi-shuffle", "all"))


def timing():
    start = read(OUT / "pr1857_start.json")
    elapsed = awake() - start["start_awake"]
    return dict(utc=utc(), awake_seconds=round(elapsed, 3),
                remaining_awake_seconds=round(start["hard_awake_seconds"] - elapsed, 3))


def checkpoint(label, **fields):
    write(OUT / f"pr1857_{label}.json", timing() | fields)
    print(label, fields.get("status", ""), flush=True)


def begin(label):
    if timing()["remaining_awake_seconds"] <= 120:
        raise TimeoutError("Reached the closeout reserve.")
    checkpoint(label + "_start", free_disk_bytes=free_disk())


def pinned(spec):
    verify(spec)
    return read(ROOT / spec["path"])


def guard():
    environment(WORK / "pr1857_cache")
    source = ROOT / "scripts/sh1723_footprint.c"
    adapted = WORK / "pr1857_footprint.c"
    code = source.read_text()
    assert code.count("seconds <= 1500") == 1
    adapted.write_text(code.replace("seconds <= 1500", "seconds <= 1800"))
    for flags, name in [((), "pr1857_footprint"), (("-DSH1723_LIBRARY", "-dynamiclib"), "pr1857_footprint.dylib")]:
        subprocess.run(["clang", "-O2", *flags, str(adapted), "-o", str(WORK / name)],
                       check=True, timeout=45)
    return [pin(path) for path in (source, adapted, WORK / "pr1857_footprint", WORK / "pr1857_footprint.dylib")]


def protect(request, result, evidence):
    query = ctypes.CDLL(str(WORK / "pr1857_footprint.dylib")).sh1723_footprint_limit
    query.restype = ctypes.c_uint64
    assert query() == LIMIT
    print(f"FOOTPRINT_ACTIVE {LIMIT}", flush=True)
    allowed = {request, result, result.with_suffix(".json.tmp"), evidence}

    def check(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
            path = ROOT.joinpath(os.fsdecode(args[0])).resolve()
            if path not in allowed and (
                any(path.is_relative_to(ROOT / folder) for folder in
                    ("data", "generated", "notes", "raw", "results", "scratch"))
                or any(part.startswith(ROOT.name + "-lane") for part in path.parts)
            ):
                raise PermissionError(f"Unexported puzzle input: {path}")
        if event in {"subprocess.Popen", "os.exec", "os.posix_spawn", "os.fork"}:
            raise PermissionError("Only the controller launches workers.")

    sys.addaudithook(check)


class Child:
    def __init__(self, name, mode, inputs, budget):
        free_disk()
        self.name, self.budget = name, budget
        self.request, self.result, self.evidence, self.log = [
            WORK / f"pr1857_{name}.{ext}" for ext in ("request.json", "worker.json", "jsonl", "log")
        ]
        write(self.request, inputs | {"budget": budget})
        for stale in (self.result, self.evidence):
            stale.unlink(missing_ok=True)
        command = [str(WORK / "pr1857_footprint"), str(LIMIT), str(budget), PYTHON, "-B",
                   str(ROOT / "scripts/pr1857_run.py"), "worker", mode,
                   *map(str, (self.request, self.result, self.evidence))]
        self.started, self.peak, self.threads = awake(), 0, 0
        with self.log.open("w") as stream:
            self.process = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT)

    def poll(self, stop=False):
        pid, code, usage = os.wait4(self.process.pid, os.WNOHANG)
        if not pid:
            rss, _, threads = task_info(self.process.pid)
            self.peak = max(self.peak, rss)
            self.threads = max(self.threads, threads)
            if not stop and self.peak < LIMIT:
                return None
            self.process.kill()
            _, code, usage = os.wait4(self.process.pid, 0)
        code = self.process.returncode = os.waitstatus_to_exitcode(code)
        state = read(self.result) or {}
        peak = max(self.peak, usage.ru_maxrss)
        if code == 0:
            status = state["status"]
        elif stop:
            status = "AWAKE_CAP"
        elif code in (-signal.SIGPROF, -signal.SIGXCPU):
            status = "CPU_CAP"
        elif code == -signal.SIGKILL and peak >= .9 * LIMIT:
            status = "MEMORY_CAP"
        else:
            raise RuntimeError(f"{self.name} exit {code}: {self.log.read_text()}")
        assert self.threads <= 1
        assert f"FOOTPRINT_ACTIVE {LIMIT}" in self.log.read_text()
        return state | dict(status=status, cpu_seconds=round(usage.ru_utime + usage.ru_stime, 6),
                            awake_seconds=round(awake() - self.started, 6), cpu_budget=self.budget,
                            peak_rss_bytes=peak, sampled_threads=self.threads, reaped=True,
                            files=[pin(p) for p in (self.request, self.result, self.evidence, self.log) if p.exists()])


def panel(agenda):
    environment(WORK / "pr1857_cache")
    results, active = {}, []
    agenda = iter(agenda)
    try:
        while True:
            stop = timing()["remaining_awake_seconds"] <= 120
            for child in active[:]:
                state = child.poll(stop)
                if state is not None:
                    active.remove(child)
                    results[child.name] = state
                    print(child.name, state["status"], state["cpu_seconds"], state.get("count", ""), flush=True)
            while len(active) < 2 and not stop:
                task = next(agenda, None)
                if task is None:
                    break
                active.append(Child(*task))
            if not active:
                return results
            sleep(.25)
    finally:
        for child in active:
            if child.process.returncode is None:
                child.process.kill()
                _, status, _ = os.wait4(child.process.pid, 0)
                child.process.returncode = os.waitstatus_to_exitcode(status)
