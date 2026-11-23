"""Sequential measured-awake worker harness for step 1652."""

from contextlib import contextmanager
from hashlib import file_digest
import json
import os
from pathlib import Path
from resource import RUSAGE_CHILDREN, getrusage
from shutil import disk_usage
import subprocess
import sys
from time import process_time

from fm1577_common import GIB, ROOT, awake, read, utc

WORK = ROOT / "generated/singleton770_1652"
OUT = ROOT / "results/singleton770_1652_20261123"
HIST = ROOT / "results/poolselect_1648_20261123"
OLD = ROOT / "results/select770_1650_20261123"
START = read(OUT / "START.json")
STOP = START["start_awake"] + START["cap_seconds"]
RESERVE = 180
CUTS = (74, 76, 88, 76, 102, 92, 88, 89, 85)
SITES = [29 * x // 27 for x in range(27)]
RULE = read(HIST / "FREEZE.json")["rule"]
ENV = os.environ | {x: "1" for x in ("PYTHONDONTWRITEBYTECODE", "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
    "BLIS_NUM_THREADS")}
ENV.update({x: str(WORK / "tmp") for x in ("TMPDIR", "TMP", "TEMP")})
ENV.update(XDG_CACHE_HOME=str(WORK / "cache"), MallocSpaceEfficient="1")
os.environ.update(ENV)


def pin(path):
    path = Path(path)
    with path.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
    return dict(path=str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
                bytes=path.stat().st_size, sha256=digest)


def checked(spec, path=None):
    path = ROOT / spec["path"] if path is None else path
    actual = pin(path)
    assert (actual["sha256"], actual["bytes"]) == (spec["sha256"], spec["bytes"]), actual
    return path


def append(name, row):
    with (OUT / f"{name}.jsonl").open("a") as stream:
        stream.write(json.dumps(row) + "\n")


def remaining():
    return STOP - awake()


def checkpoint(name, status, **details):
    row = dict(stage=name, status=status, utc=utc(), awake_seconds=awake()-START["start_awake"],
               remaining_awake_seconds=remaining(), **details)
    append("STAGES", row)
    print(name, status, round(row["awake_seconds"], 3), flush=True)


@contextmanager
def stage(name):
    if remaining() <= RESERVE:
        raise TimeoutError(f"Measured-awake closeout reserve before {name}")
    cpu = process_time()
    checkpoint(name, "START")
    try:
        yield
    except BaseException as error:
        checkpoint(name, "FAILED", error=str(error), controller_cpu_seconds=process_time()-cpu)
        raise
    else:
        checkpoint(name, "DONE", controller_cpu_seconds=process_time()-cpu)


def cpu_children():
    usage = getrusage(RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def child(label, command, cap, uses_deadline=False, allowed_cap=False, allow_error=False):
    free = disk_usage(WORK).free
    if free < 6 * GIB:
        raise OSError(f"{label}: only {free} free bytes before launch")
    now, cpu = awake(), cpu_children()
    deadline = min(now + cap, STOP - RESERVE)
    if deadline <= now:
        raise TimeoutError(f"Measured-awake closeout reserve before {label}")
    record = dict(label=label, cap_seconds=cap, effective_cap_seconds=deadline-now,
                  started_utc=utc(), free_disk_bytes=free)
    args = list(map(str, command(deadline, deadline-now) if uses_deadline else command))
    log = WORK / "tmp" / f"{label}.log"
    print(label, "child start", flush=True)
    with log.open("wb") as stream:
        try:
            run = subprocess.run(args, cwd=ROOT, env=ENV, stdout=stream, stderr=subprocess.STDOUT,
                                 timeout=max(0.01, deadline-awake()))
        except subprocess.TimeoutExpired:
            status, code = "TIME_CAP", None
        else:
            code = run.returncode
            status = "EXIT" if code == 0 else "ERROR"
    record.update(status=status, exit=code, reaped=True, awake_seconds=awake()-now,
                  cpu_seconds=cpu_children()-cpu)
    append("CHILDREN", record)
    print(label, status, round(record["awake_seconds"], 3), flush=True)
    if (status == "ERROR" and not allow_error) or (status == "TIME_CAP" and not allowed_cap):
        raise RuntimeError(f"{label}: {status}. See {log}")
    return record


def worker(label, script, cap, arguments):
    return child(label, lambda stop, budget: [sys.executable, "-B", f"scripts/{script}.py",
                                               *arguments(stop, budget)], cap,
                 uses_deadline=True, allowed_cap=True)
