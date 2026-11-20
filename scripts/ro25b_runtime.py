"""Measure awake time and supervise up to two single-worker puzzle children."""
from dataclasses import dataclass
import ctypes
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

from cn1420_run import resident
from sc1409_replay_io import pin, read, write

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/ro25b_1506"
OUT = ROOT / "results/readersoff25b_1506_20261120"
PYTHON = Path("/Users/vycdev/eyeloop/venv/bin/python")
GIB = 1 << 30
HARD = 14400
RESERVE = 240


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def remaining():
    active = Path(os.environ.get("RO25B_HANDOFF_CLOCK", OUT / "START.json"))
    return read(active)["deadline_awake"] - awake()


def checkpoint(name, **fields):
    left = remaining()
    row = dict(utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               awake_seconds=HARD-left, remaining_seconds=left,
               free_bytes=shutil.disk_usage(WORK).free, **fields)
    write(OUT / f"{name}.json", row)
    print(name, f"{row['awake_seconds']:.1f}s", flush=True)
    if left <= 0:
        raise TimeoutError("Four-hour measured awake deadline")
    return row


def setup():
    assert Path(sys.executable) == PYTHON
    for label in ("tmp", "cache", "build", "assets", "inputs", "outputs"):
        (WORK / label).mkdir(exist_ok=True, parents=True)
    for name in ("TMPDIR", "TEMP", "TMP"):
        os.environ[name] = str(WORK / "tmp")
    os.environ.update(XDG_CACHE_HOME=str(WORK / "cache"), PYTHONDONTWRITEBYTECODE="1",
                      CLANG_MODULE_CACHE_PATH=str(WORK / "cache/clang"))
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                 "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[name] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)

    def interrupted(signum, frame):
        raise KeyboardInterrupt(f"Received signal {signum}")

    for name in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(name, interrupted)


@dataclass
class Job:
    directory: Path
    cap: int
    command: object
    deadline: float | None = None
    isolated: bool = False


class Child:
    def __init__(self, job):
        self.job = job
        free = shutil.disk_usage(WORK).free
        if free < 6 * GIB or remaining() < job.cap + RESERVE:
            raise RuntimeError(f"Insufficient disk or awake time for {job.directory}")
        self.began = awake()
        if job.deadline is not None and self.began + job.cap > job.deadline:
            raise TimeoutError(f"No full solver slot before stage deadline for {job.directory}")
        job.directory.mkdir(parents=True, exist_ok=False)
        self.argv = [str(item) for item in job.command(self.began)]
        cwd = job.directory if job.isolated else ROOT
        self.launch = dict(argv=self.argv, cwd=str(cwd), cap_seconds=job.cap, free_bytes=free,
                           launched_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        write(job.directory / "launch.json", self.launch)
        with (job.directory / "log").open("wb") as stream:
            self.proc = subprocess.Popen(self.argv, cwd=cwd, stdin=subprocess.DEVNULL,
                                         stdout=stream, stderr=subprocess.STDOUT)
        self.peak = 0

    def poll(self):
        self.peak = max(self.peak, resident(self.proc.pid))
        pid, status, usage = os.wait4(self.proc.pid, os.WNOHANG)
        elapsed = awake() - self.began
        reason = None
        if not pid:
            if self.peak >= 4 * GIB:
                reason = "RSS_4_GiB"
            elif elapsed >= self.job.cap:
                reason = "AWAKE_TIMEOUT"
            if not reason:
                return None
            self.proc.kill()
            pid, status, usage = os.wait4(self.proc.pid, 0)
        self.proc.returncode = os.waitstatus_to_exitcode(status)
        self.peak = max(self.peak, usage.ru_maxrss)
        if self.peak >= 4 * GIB:
            reason = "RSS_4_GiB"
        result = dict(**self.launch, pid=pid, returncode=self.proc.returncode,
                      peak_rss_bytes=self.peak, awake_seconds=elapsed, reaped=True, watchdog=reason)
        write(self.job.directory / "child.json", result)
        if result["returncode"] and not reason:
            raise RuntimeError(f"Puzzle child failed. See {self.job.directory / 'log'}")
        return result

    def stop(self):
        if self.proc.returncode is None:
            self.proc.kill()
            pid, status, usage = os.wait4(self.proc.pid, 0)
            self.proc.returncode = os.waitstatus_to_exitcode(status)
            self.peak = max(self.peak, usage.ru_maxrss)
            write(self.job.directory / "child.json", dict(
                **self.launch, pid=pid, returncode=self.proc.returncode, peak_rss_bytes=self.peak,
                awake_seconds=awake()-self.began, reaped=True, watchdog="SUPERVISOR_CLEANUP"))


def supervise(*lanes):
    assert 1 <= len(lanes) <= 2
    active, results = {}, {}

    def advance(index, data):
        try:
            job = lanes[index].send(data)
        except StopIteration as done:
            results[index] = done.value
        else:
            active[index] = Child(job)

    try:
        for index in range(len(lanes)):
            advance(index, None)
        while active:
            for index, child in list(active.items()):
                result = child.poll()
                if result is not None:
                    del active[index]
                    advance(index, result)
            if active:
                time.sleep(.15)
    finally:
        for child in active.values():
            child.stop()
    return [results[i] for i in range(len(lanes))]


def pair_jobs(*jobs):
    def once(job):
        return (yield job)
    return supervise(*(once(job) for job in jobs))


def git(*args):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *map(str, args)], cwd=ROOT, timeout=90)


def checked(spec, base=ROOT):
    path = base / spec["path"]
    actual = pin(path)
    assert all(actual[k] == spec[k] for k in ("bytes", "sha256")), path
    return path


def committed(path, revision):
    rel = path.relative_to(ROOT)
    assert git("show", f"{revision}:{rel}") == path.read_bytes(), (revision, rel)
    return git("log", "-1", "--format=%H", revision, "--", str(rel)).decode().strip()


def publish(paths, message):
    """Publish only explicit task paths, and rebase on concurrent lane pushes."""
    git("add", "--", *map(str, paths))
    subprocess.run([PYTHON, "-B", "scripts/check_artifact_budget.py"], cwd=ROOT, check=True, timeout=60)
    git("diff", "--cached", "--check")
    print(git("commit", "-m", message).decode(), flush=True)
    while remaining() > 30:
        result = subprocess.run(["git", "-c", "pack.threads=1", "push", "origin", "main"],
                                cwd=ROOT, capture_output=True, text=True, timeout=90)
        if result.returncode == 0:
            print(result.stderr, flush=True)
            return git("rev-parse", "HEAD").decode().strip()
        if not any(term in result.stderr for term in ("non-fast-forward", "fetch first")):
            raise RuntimeError(result.stderr)
        print(git("pull", "--rebase", "origin", "main").decode(), flush=True)
    raise TimeoutError("Four-hour limit blocks further push retries")
