"""Clock, ownership and compact receipts for step 1563."""
from datetime import datetime, timezone
from hashlib import file_digest
import json
from pathlib import Path
import resource
import shutil
import time

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/fl1563"
GRADE = ROOT / "results/coregate360_1551_20261121/grade"
FLAT = ROOT / "results/flatlaw_1563_20261121"
START = WORK / "START.json"
GIB = 1 << 30


def load(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")
    temp.replace(path)


def pin(path, base=ROOT):
    with path.open("rb") as stream:
        sha = file_digest(stream, "sha256").hexdigest()
    return dict(path=str(path.relative_to(base)), bytes=path.stat().st_size, sha256=sha)


def check():
    start = load(START)
    now = datetime.now(timezone.utc)
    awake_seconds = time.clock_gettime(time.CLOCK_UPTIME_RAW) - start["awake"]
    free = shutil.disk_usage(ROOT).free
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss  # bytes on macOS
    if awake_seconds >= start["limit_seconds"]:
        raise TimeoutError("3.5-hour awake cap")
    if free < 6 * GIB:
        raise OSError("Free space below 6 GiB")
    if peak >= 4 * GIB:
        raise MemoryError("4 GiB process watchdog")
    return dict(utc=now.isoformat(), awake_seconds=round(awake_seconds, 3),
                free_bytes=free, peak_rss_bytes=peak)


def checkpoint(directory, stage, **values):
    row = dict(stage=stage, **check(), **values)
    write(directory / f"{stage}.json", row)
    print(stage, row["awake_seconds"], row.get("status"), flush=True)
    return row
