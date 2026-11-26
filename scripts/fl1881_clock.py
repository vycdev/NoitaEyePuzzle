"""Time and checkpoint the Noita opening-tree language pilot."""

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import shutil
import time

OUT = Path("results/forklang_1881_20261127")
WORK = Path("generated/forklang_1881")
CLOCK = OUT / "CLOCK.jsonl"
LIMITS = (900, 2400, 3000, 900)
TOTAL = 9000
MIN_DISK = 6 * 1024**3
START = datetime.fromisoformat("2026-11-26T23:44:10+00:00")


def load(path):
    return json.loads(Path(path).read_bytes())


def write(path, result):
    with Path(path).open("x", encoding="utf-8") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2, sort_keys=True)
        stream.write("\n")


def pin(path):
    path = Path(path)
    payload = path.read_bytes()
    return dict(path=str(path), bytes=len(payload), sha256=sha256(payload).hexdigest())


def uptime():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def elapsed():
    with CLOCK.open() as stream:
        return uptime() - json.loads(stream.readline())["uptime_anchor"]


def event(name, **details):
    row = dict(event=name, utc=datetime.now(timezone.utc).isoformat(), **details)
    if name != "start":
        row["awake_seconds"] = round(elapsed(), 6)
    with CLOCK.open("x" if name == "start" else "a") as stream:
        print(json.dumps(row), file=stream)
    print(json.dumps(row), flush=True)


def check(deadline=TOTAL):
    if elapsed() >= min(deadline, TOTAL):
        raise TimeoutError("FORKLANG awake-time limit reached")
    if shutil.disk_usage(".").free < MIN_DISK:
        raise RuntimeError("FORKLANG disk fell below 6 GiB free")


@contextmanager
def stage(number):
    entered = elapsed()
    with CLOCK.open() as stream:
        log = [json.loads(line) for line in stream]
    starts = [row["awake_seconds"] for row in log
              if row["event"] == "stage_work_start" and row.get("stage") == number]
    deadline = (0 if number == 0 else min(starts, default=entered)) + LIMITS[number]
    cpu_start = time.process_time()
    check(deadline)
    event("stage_start", stage=number, deadline_awake_seconds=round(deadline, 6))
    try:
        yield lambda: check(deadline)
        check(deadline)
    except BaseException as failure:
        event("stage_incomplete", stage=number, reason=str(failure),
              cpu_seconds=round(time.process_time() - cpu_start, 6))
        raise
    else:
        event("stage_complete", stage=number, stage_awake_seconds=round(elapsed() - entered, 6),
              cpu_seconds=round(time.process_time() - cpu_start, 6))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start-now", action="store_true", help="Use a fresh clock for a replay")
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    start = now if args.start_now else START
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    event("start", conservative_start_utc=start.isoformat(),
          uptime_anchor=uptime() - (now - start).total_seconds(),
          free_disk_bytes=shutil.disk_usage(".").free,
          start_method="UTC start observed on this awake Mac, mapped to CLOCK_UPTIME_RAW")
