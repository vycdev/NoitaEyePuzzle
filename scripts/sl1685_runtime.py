"""Awake deadlines, pinned artifacts and two single-threaded workers."""

import asyncio
from hashlib import file_digest
import json
import os
from pathlib import Path
import resource
import shutil
import subprocess

from fm1577_common import GIB, PYTHON, ROOT, awake, read, utc, write

WORK = ROOT / "generated/smoothladder29_1685"
OUT = ROOT / "results/smoothladder29_1685_20261123"
FREEZE = OUT / "FREEZE.json"
START = OUT / "START.json"
LIMIT = 6 * GIB
RESERVE = 180
CAPS = {"setup": 1800, "rank": 900, "tiny": 240, "opened": 4500,
        "smooth": 300, "random": 10, "finish": 600, "pool": 300}
ENV = os.environ | {name: "1" for name in (
    "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")}
ENV.update({name: str(WORK / "tmp") for name in ("TMPDIR", "TMP", "TEMP")})
ENV.update({name: str(WORK / "cache") for name in (
    "XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX", "CLANG_MODULE_CACHE_PATH")})
ENV.update(PYTHONDONTWRITEBYTECODE="1", MallocSpaceEfficient="1")
os.environ.update(ENV)


def pin(path):
    path = Path(path)
    with path.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
    return dict(path=str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path),
                bytes=path.stat().st_size, sha256=digest)


def checked(spec, path=None):
    actual = Path(path) if path is not None else ROOT / spec["path"]
    seen = pin(actual)
    assert all(seen[field] == spec[field] for field in ("bytes", "sha256")), actual
    return actual


def journal(name, row):
    with (OUT / (name + ".jsonl")).open("a") as stream:
        stream.write(json.dumps(row) + "\n")


def hard_end():
    start = read(START)
    return start["start_awake"] + start["hard_seconds"]


def checkpoint(stage, status, **fields):
    stamp = dict(stage=stage, status=status, utc=utc(),
                 elapsed_awake_seconds=awake() - read(START)["start_awake"],
                 remaining_awake_seconds=hard_end() - awake(), **fields)
    journal("STAGES", stamp)
    print(stage, status, f"{stamp['elapsed_awake_seconds']:.1f}s awake", flush=True)
    return stamp


def begin(stage, cap=None, anchor=None):
    stop = hard_end() - RESERVE
    if cap is not None:
        stop = min(stop, (anchor if anchor is not None else awake()) + cap)
    if awake() >= stop:
        checkpoint(stage, "TIME_LIMIT", deadline_awake=stop)
        raise TimeoutError(stage)
    checkpoint(stage, "START", deadline_awake=stop, free_bytes=shutil.disk_usage(WORK).free)
    return stop


def setup_dirs():
    for name in ("tmp", "cache", "logs", "packets", "evaluator", "sources", "keys", "outputs"):
        (WORK / name).mkdir(parents=True, exist_ok=True)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def committed(path):
    path = Path(path)
    rel = str(path.relative_to(ROOT))
    contents = subprocess.check_output(["git", "show", f"HEAD:{rel}"], cwd=ROOT, timeout=15)
    assert contents == path.read_bytes(), rel
    return pin(path)


class Workers:
    def __init__(self):
        self.slots = asyncio.Semaphore(2)

    async def run(self, label, mode, stop, *inputs, output=None, cap=None, curl=False):
        from wd1579_run import resident

        output = output or WORK / "outputs" / f"{label}.json"
        cap = CAPS[mode] if cap is None else cap
        async with self.slots:
            free, started, stamp = shutil.disk_usage(WORK).free, awake(), utc()
            deadline = min(stop, started + cap, hard_end() - RESERVE)
            status, usage, peak, process = "EXIT", None, 0, None
            if free < LIMIT:
                status = "DISK_FLOOR"
            elif deadline - started < 1:
                status = "TIME_CAP"
            else:
                if curl:
                    command = ["/usr/bin/curl", "-fsSL", "--max-time", str(cap - 1),
                               "--max-filesize", "5000000", inputs[0], "-o", output]
                else:
                    command = [PYTHON, "-B", ROOT / "scripts/sl1685_worker.py",
                               mode, output, deadline, *inputs]
                with (WORK / "logs" / f"{label}.log").open("x") as log:
                    process = subprocess.Popen(list(map(str, command)), cwd=ROOT, env=ENV,
                                               stdout=log, stderr=subprocess.STDOUT)
                try:
                    while True:
                        pid, state, usage = os.wait4(process.pid, os.WNOHANG)
                        if pid:
                            break
                        peak = max(peak, resident(process.pid))
                        if awake() >= deadline or peak >= LIMIT:
                            status = "MEMORY_CAP" if peak >= LIMIT else "TIME_CAP"
                            break
                        await asyncio.sleep(0.25)
                finally:
                    if usage is None:
                        process.kill()
                        _, state, usage = os.wait4(process.pid, 0)
                    process.returncode = os.waitstatus_to_exitcode(state)
                    peak = max(peak, usage.ru_maxrss)
                    if status == "EXIT" and peak >= LIMIT:
                        status = "MEMORY_CAP"
                    if status == "EXIT" and process.returncode:
                        status = "ERROR"
            row = dict(label=label, mode=mode, status=status, start_utc=stamp, end_utc=utc(),
                       awake_seconds=awake()-started, free_disk_bytes=free, cap_seconds=cap,
                       effective_cap_seconds=max(0, deadline-started), peak_rss_bytes=peak,
                       returncode=process.returncode if process else None,
                       cpu_seconds=usage.ru_utime+usage.ru_stime if usage else 0,
                       launched=process is not None, reaped=usage is not None)
            journal("CHILDREN", row)
            if not curl:
                print(label, status, f"{row['awake_seconds']:.1f}s", flush=True)
            return row, read(output) if output.is_file() and not curl else {}, output
