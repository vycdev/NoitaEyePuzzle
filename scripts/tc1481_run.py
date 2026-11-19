"""Run TIEDCRIB with two single-worker children, local output and bounded resources."""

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
OUT = ROOT / "results/tiedcrib_1481_20261119"
WORK = OUT / "generated"
CLOCK = OUT / "CLOCK.jsonl"
PYTHON = Path("/Users/vycdev/eyeloop/venv/bin/python")
SCRIPT = Path(__file__).resolve()
GIB = 1 << 30
LIMIT = 12600
CLOSEOUT = 240


def read(path):
    return json.loads((ROOT/path).read_bytes())


def write(path, contents):
    path = ROOT/path
    temporary = WORK / f"{path.name}.{os.getpid()}.tmp"
    temporary.write_text(json.dumps(contents, sort_keys=True, indent=2, allow_nan=False) + "\n")
    temporary.replace(path)


def pin(path):
    path = ROOT/path
    with path.open("rb") as stream:
        sha = file_digest(stream, "sha256").hexdigest()
    return dict(path=str(path.relative_to(ROOT)), bytes=path.stat().st_size, sha256=sha)


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def remaining():
    with CLOCK.open() as stream:
        start = json.loads(stream.readline())
    return LIMIT - start["awake_seconds"] - (awake() - start["awake_clock"])


def clock(stage, **details):
    row = dict(stage=stage, utc=datetime.now(timezone.utc).isoformat(),
               awake_seconds=LIMIT-remaining(), free_bytes=shutil.disk_usage(WORK).free,
               **details)
    with CLOCK.open("a") as stream:
        stream.write(json.dumps(row, sort_keys=True) + "\n")
    print(stage, round(row["awake_seconds"], 2), details, flush=True)
    return row


def environment():
    tmp = WORK/"tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    return os.environ | {
        "TMPDIR": str(tmp), "TEMP": str(tmp), "TMP": str(tmp),
        "PYTHONDONTWRITEBYTECODE": "1", "XDG_CACHE_HOME": str(WORK/"cache"),
        "CLANG_MODULE_CACHE_PATH": str(WORK/"cache/clang"),
        **{env: "1" for env in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                                "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS")},
    }


class Child:
    def __init__(self, label, args, cap, payload=None):
        self.began = awake()
        self.cap = cap
        self.free = shutil.disk_usage(WORK).free
        if self.free < 6*GIB:
            raise RuntimeError("The 6 GiB free-disk launch floor was reached")
        self.peak = 0
        self.reason = None
        directory = WORK/"jobs"
        directory.mkdir(exist_ok=True)
        self.output = directory/f"{label}.out"
        self.log = directory/f"{label}.err"
        if payload is not None:
            write(directory/f"{label}.json", payload)
        with self.output.open("wb") as out, self.log.open("wb") as err:
            self.proc = subprocess.Popen(
                list(map(str, args)), cwd=ROOT, env=environment(),
                stdin=subprocess.DEVNULL, stdout=out, stderr=err, start_new_session=True,
            )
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
        self.peak = max(self.peak, int(usage.ru_maxrss))
        if self.peak >= 4*GIB:
            self.reason = "memory"
        if self.elapsed > self.cap + 0.15 and self.reason is None:
            self.reason = "time"
        return True

    def kill(self, reason):
        if self.proc.returncode is None:
            self.reason = reason
            try:
                os.kill(self.proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            self.reap(0)

    def poll(self):
        if self.reap(os.WNOHANG):
            return True
        if self.monitored is not None:
            try:
                self.peak = max(self.peak, self.monitored.memory_info().rss)
            except psutil.NoSuchProcess:
                pass
        if self.peak >= 4*GIB:
            self.kill("memory")
        elif awake()-self.began >= self.cap:
            self.kill("time")
        return self.proc.returncode is not None

    def receipt(self):
        timing = dict(awake_seconds=round(self.elapsed, 4), peak_rss_bytes=self.peak,
                      watchdog=self.reason, reaped=True)
        if self.reason:
            return dict(timing=timing, verdict="TIMEOUT")
        if self.proc.returncode:
            raise RuntimeError(f"{self.log.name} exit {self.proc.returncode}: {self.log.read_text()[-5000:]}")
        return (json.loads(self.output.read_bytes()) if self.output.stat().st_size else {}) | dict(timing=timing)


def bounded_time(cap):
    if remaining() < CLOSEOUT + cap:
        raise TimeoutError("The awake-time limit has reached the closeout reserve")
    if not 0 < cap <= 600:
        raise ValueError("Invalid per-child cap")
    return cap


def one_child(label, args, cap):
    child = Child(label, args, bounded_time(cap))
    try:
        while not child.poll():
            time.sleep(0.1)
        return child.receipt()
    finally:
        child.kill("controller shutdown")


def batch(jobs, cap, workers=2):
    pending = deque(jobs)
    active = {}
    try:
        while pending or active:
            while pending and len(active) < workers:
                bounded_time(cap)
                label, payload = pending.popleft()
                path = WORK/"jobs"/f"{label}.json"
                command = [PYTHON, "-B", SCRIPT, "solve", path, str(cap)]
                active[label] = Child(label, command, cap, payload)
            finished = [label for label, child in active.items() if child.poll()]
            for label in finished:
                yield label, active.pop(label).receipt()
            if active and not finished:
                time.sleep(0.1)
    finally:
        for child in active.values():
            child.kill("controller shutdown")


def interrupted(signum, frame):
    raise KeyboardInterrupt(f"Stopped by signal {signum}")


def child_main(path, cap):
    tp = awake()
    from tc1481_model import solve

    data = read(path)
    result = solve(cap=max(0.05, cap-(awake()-tp)-0.75), **data)
    if data.get("eye"):
        result = {"verdict": result["verdict"]}
    else:
        result["solver_child_awake"] = round(awake()-tp, 4)
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, interrupted)
    command, *args = sys.argv[1:]
    if command == "solve":
        child_main(args[0], float(args[1]))
    else:
        from tc1481_stages import dispatch

        dispatch(command, args)
