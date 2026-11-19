"""Time and reap one owned puzzle-audit child at a time on macOS."""

import argparse
import ctypes
import os
import signal
import subprocess
import sys

from lb1394_common import GIB, ROOT, awake, free_disk, load, utc, write
from pt1436_watch import Task, inspect

OUT = ROOT / "results/select38_1450_20261119"
WORK = ROOT / "generated/sl1450"


def checkpoint(name, **detail):
    start = load(OUT / "START.json")
    write(OUT / f"{name}.json", dict(utc=utc(), awake_seconds=awake()-start["start_awake"],
                                   free_bytes=free_disk(), **detail))


def interrupt(signum, frame):
    raise KeyboardInterrupt(f"Audit supervisor received signal {signum}")


def run(stage):
    start = load(OUT / "START.json")
    hard = start["start_awake"] + start["measured_limit_seconds"]
    deadline = min(hard, start["start_awake"] + start["stage0_limit_seconds"]) if stage == "stage0" else hard
    if awake() >= deadline:
        raise TimeoutError(f"No awake time remaining for {stage}")
    checkpoint(f"{stage.upper()}_START", deadline_awake=deadline)
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, interrupt)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", XDG_CACHE_HOME=str(WORK / "cache"))
    for variable in ("TMPDIR", "TEMP", "TMP"):
        env[variable] = str(WORK / "tmp")
    for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                     "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        env[variable] = "1"
    cmd = [sys.executable, "-B", str(ROOT / "scripts/sl1450_audit.py"), stage]
    rss = 0
    missed_samples = 0
    begun = awake()
    with (WORK / f"{stage}.log").open("a") as log, subprocess.Popen(
        cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT
    ) as child:
        reason = None
        try:
            while True:
                try:
                    code = child.wait(timeout=.5)
                    break
                except subprocess.TimeoutExpired:
                    task = Task()
                    measured = inspect(child.pid, 4, 0, ctypes.byref(task), ctypes.sizeof(task))
                    rss = max(rss, task.resident)
                    missed_samples = missed_samples + 1 if measured <= 0 else 0
                    if child.poll() is not None:
                        code = child.returncode
                        break
                    if missed_samples >= 2:
                        reason = "live RSS unavailable"
                    elif rss >= 4 * GIB:
                        reason = "4 GiB RSS"
                    elif awake() >= deadline:
                        reason = "awake limit"
                    if reason:
                        raise RuntimeError(f"{stage} watchdog stopped child: {reason}")
        finally:
            if child.poll() is None:
                child.kill()
            code = child.wait()
            checkpoint(f"{stage.upper()}_CHILD", elapsed_seconds=awake()-begun, pid=child.pid,
                       returncode=code, sampled_peak_rss_bytes=rss, watchdog=reason, reaped=True)
    if code:
        raise subprocess.CalledProcessError(code, cmd)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "stage1"))
    run(parser.parse_args().stage)
