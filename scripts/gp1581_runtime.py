"""Local clock, file pins and resource checks for the W4 practice packet."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess

from fm1577_common import GIB, PYTHON, ROOT, awake, read, utc, write

WORK = ROOT / "generated/gp1581"
OUT = ROOT / "results/w4gatepack_1581_20261122"
LIMITS = {0: 1500, 1: 2400, 2: 1500, 3: 3600}
CLOSEOUT = 180


def pin(path):
    path = Path(path)
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return dict(path=str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path),
                bytes=path.stat().st_size, sha256=digest)


def same_bytes(actual, expected):
    return (actual["bytes"], actual["sha256"]) == (expected["bytes"], expected["sha256"])


def resources():
    vm = subprocess.check_output(["vm_stat"], text=True, timeout=10)
    size = int(re.search(r"page size of (\d+) bytes", vm)[1])
    pages = {kind: int(re.search(rf"^Pages {kind}:\s+(\d+)", vm, re.M)[1])
             for kind in ("free", "inactive")}
    return dict(disk_free_bytes=shutil.disk_usage(WORK).free, vm_page_bytes=size,
                vm_pages=pages, free_plus_inactive_bytes=size * sum(pages.values()))


def setup():
    os.umask(0o077)
    for name in ("tmp", "cache"):
        (WORK / name).mkdir(exist_ok=True)
    for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[key] = "1"
    for key in ("TMPDIR", "TMP", "TEMP"):
        os.environ[key] = str(WORK / "tmp")
    for key in ("XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX", "CLANG_MODULE_CACHE_PATH"):
        os.environ[key] = str(WORK / "cache")


def hard_end():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"]


def checkpoint(name, **fields):
    now = awake()
    row = dict(utc=utc(), clock_awake=now, awake_seconds=round(now - hard_end() + 9000, 3),
               remaining_seconds=round(hard_end() - now, 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row["awake_seconds"], fields.get("status", ""), flush=True)
    return row


def begin(stage):
    stats = resources()
    now = awake()
    end = hard_end() - CLOSEOUT
    target = OUT / f"STAGE{stage}_START.json"
    if target.exists():
        return read(target)["deadline_awake"]
    if stats["disk_free_bytes"] < 6 * GIB:
        raise OSError("Disk free fell below 6 GiB")
    if stage == 0:
        now = read(OUT / "START.json")["start_awake"]
    if stage == 4 and end - now < 1800:
        checkpoint("STAGE4", status="SKIPPED", reason="Under 30 minutes remained after reserving closeout",
                   resources=stats)
        return None
    deadline = min(end, now + LIMITS.get(stage, end - now))
    require_time(deadline)
    checkpoint(f"STAGE{stage}_START", status="RUNNING", deadline_awake=deadline, resources=stats)
    return deadline


def require_time(deadline):
    if awake() >= deadline:
        raise TimeoutError("The measured-awake stage limit was reached")
