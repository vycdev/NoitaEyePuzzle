"""Clock, archived build and owned-child limits for the Separator practice job."""
from datetime import datetime
from pathlib import Path
import os
import signal
import subprocess
import sys
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, task_info, utc, verify, write

OUT = ROOT / "results/longcrib_2045_20261128"
WORK = OUT / "generated"
BUILD = WORK / "build"
START = OUT / "START.json"
LANE1 = ROOT.parent / "NoitaEyePuzzle"
LANE2 = ROOT.parent / "NoitaEyePuzzle-lane2"
SB = Path("results/symbreak_2005_20261128")
PN = Path("results/panel30_2020_20261128")
HARD = 3 * 3600
RESERVE = 120
MEMORY = 5 << 30


def init():
    environment(WORK / "tmp")
    if not START.exists():
        anchor = os.environ.get("LC2045_START_UTC", utc())
        elapsed = time.time() - datetime.fromisoformat(anchor).timestamp()
        write(START, dict(utc=anchor, start_awake=awake() - elapsed, hard_awake_seconds=HARD,
                          free_bytes=free_disk(), clock="macOS CLOCK_UPTIME_RAW"))


def remaining():
    return read(START)["start_awake"] + HARD - awake()


def check():
    if remaining() <= RESERVE:
        raise TimeoutError("Measured awake deadline less the closeout reserve")
    return free_disk()


def checkpoint(name, status, **details):
    row = dict(status=status, utc=utc(), awake_seconds=round(HARD - remaining(), 3),
               hard_remaining_seconds=round(remaining(), 3), **details)
    write(OUT / f"{name}.json", row)
    print(name, status, row["awake_seconds"], flush=True)
    return row


def rebuild():
    first_path, second_path = LANE1 / SB / "FREEZE.json", LANE2 / PN / "FREEZE.json"
    first, second = read(first_path), read(second_path)
    assert first["solver"] == second["A"]["reader"] == "js2005-v1"
    assert first["backend_binary"] == second["builds"]["backend"]
    backend = verify(first["backend_binary"])
    source = {row["path"]: verify(row) for row in first["source"]}
    selected = tuple(p for p in source if Path(p).name.startswith(
        ("sb2005_", "jl1966_", "jc1962_", "mf1956_", "sh1723_")))
    peer_source = {row["path"]: row for row in second["worker_sources"] + second["builds"]["source_pins"]}
    for name in selected:
        assert source[name] == peer_source[name], name
    commands = [
        ["clang", "-O2", "scripts/jl1966_limit.c", "-o", str(BUILD / "jl1966_limit")],
        ["clang", "-O2", "-dynamiclib", "-DSH1723_LIBRARY", "scripts/sh1723_limit.c",
         "-Wl,-install_name," + str(LANE1 / "results/joinlow_1966_20261128/generated/mf1956_vm.dylib"),
         "-o", str(BUILD / "mf1956_vm.dylib")],
    ]
    BUILD.mkdir(parents=True, exist_ok=True)
    for command in commands:
        check()
        subprocess.run(command, cwd=ROOT, check=True, timeout=60)
    (BUILD / "jl1966_limit").replace(BUILD / "js2005-v1")
    binaries = {}
    for label, name in (("launcher", "js2005-v1"), ("guard", "mf1956_vm.dylib")):
        verify(first["build"][label], LANE1 / first["build"][label]["path"])
        verify(second["builds"]["binaries"][label], LANE2 / second["builds"]["binaries"][label]["path"])
        verify(first["build"][label], BUILD / name)
        binaries[label] = verify(second["builds"]["binaries"][label], BUILD / name)
    return dict(freezes=[pin(first_path), pin(second_path)], binaries=binaries,
                source=list(source.values()), shared_source_matches=len(selected), backend=backend,
                commands=commands)


class Child:
    """Run one guarded worker and collect kernel CPU time even on interruption."""

    def __init__(self, script, args, log, hard_cpu, build=BUILD):
        self.free = free_disk()
        self.log = log
        self.started = awake()
        self.cpu = 0
        self.rss = 0
        self.threads = 0
        self.outcome = None
        with log.open("ab", buffering=0) as stream:
            self.proc = subprocess.Popen(
                [str(build / "js2005-v1"), str(MEMORY), str(hard_cpu), sys.executable, "-B",
                 str(ROOT / "scripts" / script), *map(str, args)], cwd=ROOT,
                stdout=stream, stderr=subprocess.STDOUT)

    def poll(self, kill=False):
        if self.outcome is not None:
            return self.outcome
        if kill:
            try:
                self.proc.kill()
            except ProcessLookupError:
                pass
        pid, status, usage = os.wait4(self.proc.pid, 0 if kill else os.WNOHANG)
        if not pid:
            rss, cpu, threads = task_info(self.proc.pid)
            self.rss = max(self.rss, rss)
            self.cpu = cpu if cpu is not None else self.cpu
            self.threads = max(self.threads, threads)
            if self.rss >= MEMORY or self.threads > 1:
                return self.poll(kill=True)
            return None
        self.proc.returncode = os.waitstatus_to_exitcode(status)
        self.outcome = dict(returncode=self.proc.returncode, reaped=True,
                            cpu_seconds=round(usage.ru_utime + usage.ru_stime, 6),
                            peak_rss_bytes=max(self.rss, usage.ru_maxrss),
                            peak_sampled_threads=self.threads,
                            free_bytes_before=self.free, awake_seconds=round(awake() - self.started, 6))
        return self.outcome

    def wait(self, *, stage_deadline=True):
        try:
            while (result := self.poll()) is None:
                if stage_deadline:
                    check()
                time.sleep(.25)
            return result
        finally:
            if self.outcome is None:
                self.poll(kill=True)


def interrupt(_number, _frame):
    raise KeyboardInterrupt


def install_interrupts():
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, interrupt)
