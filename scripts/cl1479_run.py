"""Run the bounded CRIBL1249 stages using owned single-worker child jobs."""
from collections import deque
from datetime import datetime, timezone
from hashlib import file_digest
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

import psutil

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/cribl1249_1479_20261119"
WORK = OUT / "generated"
CLOCK = OUT / "CLOCK.jsonl"
PYTHON = Path("/Users/vycdev/eyeloop/venv/bin/python")
SCRIPT = Path(__file__).resolve()
GIB = 1 << 30
LIMIT = 3 * 3600
CLOSEOUT = 120
CAP = 600
SYNTHETIC_SCRIPTS = ("cl1479_model.py", "cl1479_run.py", "cl1479_controls.py",
                     "cl1479_oracle.cpp", "cl1479_pilot.py", "cl1479_sources.py",
                     "cl1479_orbits.py")


def read(path):
    return json.loads((ROOT / path).read_bytes())


def write(path, contents):
    path = ROOT / path
    temporary = WORK / f"{path.name}.{os.getpid()}.tmp"
    temporary.write_text(json.dumps(contents, sort_keys=True, indent=2, allow_nan=False) + "\n")
    temporary.replace(path)


def pin(path):
    path = ROOT / path
    with path.open("rb") as stream:
        sha = file_digest(stream, "sha256").hexdigest()
    return dict(path=str(path.relative_to(ROOT)), bytes=path.stat().st_size, sha256=sha)


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def clock(stage, **details):
    now = datetime.now(timezone.utc)
    with CLOCK.open() as stream:
        start = json.loads(stream.readline())
    elapsed = start["awake_seconds"] + awake() - start["awake_clock"]
    row = dict(stage=stage, utc=now.isoformat(), awake_seconds=elapsed,
               remaining_seconds=LIMIT-elapsed, free_bytes=shutil.disk_usage(WORK).free,
               **details)
    with CLOCK.open("a") as stream:
        stream.write(json.dumps(row, sort_keys=True) + "\n")
    print(stage, round(elapsed, 3), details, flush=True)
    return row


def child_environment():
    tmp = WORK / "tmp"
    tmp.mkdir(exist_ok=True)
    return os.environ | {"TMPDIR": str(tmp), "TMP": str(tmp), "TEMP": str(tmp),
                         "XDG_CACHE_HOME": str(WORK / "cache"),
                         "CLANG_MODULE_CACHE_PATH": str(WORK / "cache/clang"),
                         "PYTHONDONTWRITEBYTECODE": "1", "OMP_NUM_THREADS": "1",
                         "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
                         "VECLIB_MAXIMUM_THREADS": "1", "BLIS_NUM_THREADS": "1",
                         "NUMEXPR_NUM_THREADS": "1"}


class Child:
    def __init__(self, label, args, cap, payload):
        self.label = label
        self.began = awake()
        self.cap = cap
        self.free = shutil.disk_usage(WORK).free
        if self.free < 6 * GIB:
            raise RuntimeError("The 6 GiB free-disk launch floor was reached")
        self.peak = 0
        self.reason = None
        self.elapsed = None
        self.job_dir = WORK / "jobs"
        self.job_dir.mkdir(exist_ok=True)
        inp = self.job_dir / f"{label}.input.json"
        raw = self.job_dir / f"{label}.out"
        log = self.job_dir / f"{label}.err"
        self.raw = raw
        if payload is not None:
            write(inp, payload)
        with raw.open("wb") as out, log.open("wb") as err:
            self.proc = subprocess.Popen(
                list(map(str, args)), cwd=ROOT, env=child_environment(),
                stdin=subprocess.DEVNULL, stdout=out, stderr=err, start_new_session=True)
        try:
            self.monitored = psutil.Process(self.proc.pid)
        except psutil.NoSuchProcess:
            self.monitored = None

    def reap(self, options):
        pid, status, usage = os.wait4(self.proc.pid, options)
        if not pid:
            return False
        self.elapsed = awake() - self.began
        self.proc.returncode = os.waitstatus_to_exitcode(status)
        # macOS reports ru_maxrss in bytes.
        self.peak = max(self.peak, usage.ru_maxrss)
        if self.peak >= 4 * GIB:
            self.reason = "memory"
        return True

    def kill(self, reason):
        if self.proc.returncode is not None:
            return
        self.reason = reason
        try:
            os.killpg(self.proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        self.reap(0)

    def poll(self):
        if self.reap(os.WNOHANG):
            return True
        try:
            if self.monitored is not None:
                self.peak = max(self.peak, self.monitored.memory_info().rss)
        except psutil.NoSuchProcess:
            return False
        if self.peak >= 4 * GIB:
            self.kill("memory")
        elif awake() - self.began >= self.cap:
            self.kill("time")
        return self.reason is not None

    def receipt(self):
        timing = dict(awake_seconds=round(self.elapsed, 4), peak_rss_bytes=self.peak,
                      cap_seconds=self.cap, free_bytes=self.free, watchdog=self.reason,
                      exit_code=self.proc.returncode, reaped=True)
        if self.reason:
            return dict(timing=timing, verdict="TIMEOUT")
        if self.proc.returncode:
            log = self.job_dir / f"{self.label}.err"
            raise RuntimeError(f"{self.label} exited {self.proc.returncode}: {log.read_text()[-5500:]}")
        if self.raw.stat().st_size == 0:
            return dict(timing=timing)
        return json.loads(self.raw.read_bytes()) | dict(timing=timing)


def remaining():
    with CLOCK.open() as stream:
        start = json.loads(stream.readline())
    return LIMIT - start["awake_seconds"] - (awake() - start["awake_clock"])


def batch(jobs, job_cap=CAP, workers=2):
    """Yield completed jobs in completion order and reap children on any exit."""
    pending = deque(jobs)
    active = {}
    try:
        while pending or active:
            while pending and len(active) < workers:
                if remaining() <= CLOSEOUT:
                    raise TimeoutError("Three-hour limit reached with closeout time reserved")
                label, payload = pending.popleft()
                cap = min(job_cap, remaining() - CLOSEOUT)
                file = WORK / "jobs" / f"{label}.input.json"
                # The watchdog includes process startup, model build and solve.
                cmd = [PYTHON, "-B", SCRIPT, "solve", file, str(cap)]
                active[label] = Child(label, cmd, cap, payload)
            finished = [label for label, job in active.items() if job.poll()]
            for label in finished:
                yield label, active.pop(label).receipt()
            if active and not finished:
                time.sleep(0.15)
    finally:
        for job in active.values():
            job.kill("controller shutdown")


def one_child(label, argv, cap):
    cap = min(cap, remaining() - CLOSEOUT)
    if cap <= 0:
        raise TimeoutError("Three-hour limit reached with closeout time reserved")
    job = Child(label, argv, cap, None)
    try:
        while not job.poll():
            time.sleep(0.15)
        return job.receipt()
    finally:
        if job.proc.returncode is None:
            job.kill("controller shutdown")


def child_main(path, cap):
    from cl1479_model import relabel_agrees, solve

    data = read(path)
    copies = data.pop("copies")
    eye = data.pop("eye", False)
    if eye:
        assert not data.get("replay")
    if not relabel_agrees(copies):
        result = dict(verdict="UNSAT", method="inconsistent glyph relabelling")
    else:
        if data.get("size") == 2 and data.get("crib") is None:
            from cl1479_orbits import common_two
            common = common_two(copies[0], data["n"], data["law"])
        else:
            common = False
        result = (dict(verdict="SAT", method="common-move two-reader orbit")
                  if common else solve(copies[0], cap=cap, **data))
    if eye:
        result = {"verdict": result["verdict"]}
    print(json.dumps(result), flush=True)


def interrupted(signum, frame):
    raise KeyboardInterrupt(f"Stopped by signal {signum}")


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, interrupted)
    signal.signal(signal.SIGHUP, interrupted)
    stage = sys.argv[1]
    if stage == "solve":
        child_main(Path(sys.argv[2]), float(sys.argv[3]))
    elif stage == "0":
        from cl1479_controls import stage0
        stage0()
    elif stage == "stage1":
        from cl1479_pilot import stage1
        stage1()
    elif stage == "sources":
        from cl1479_sources import prepare
        prepare()
    else:
        from cl1479_pilot import target
        target(stage)
