"""Local clocks, pins and receipts for the step 1874 puzzle comparison."""

import json
import resource
from datetime import datetime, timezone
from pathlib import Path
from shutil import disk_usage
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time

OUT = Path("results/postfork_1874_20261126")
WORK = OUT / "generated"
START = json.loads((OUT / "START.json").read_text())
STAGE_CPU_START = process_time()


def load(path):
    return json.loads(Path(path).read_bytes())


def save(name, data, directory=OUT):
    path = directory / name
    assert not path.exists(), path
    temp = WORK / f"{name}.tmp"
    temp.write_text(json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n")
    temp.replace(path)


def clock_log():
    path = OUT / "CLOCK.jsonl"
    return [json.loads(row) for row in path.read_text().splitlines()] if path.exists() else []


def cpu_now():
    child = resource.getrusage(resource.RUSAGE_CHILDREN)
    return process_time() + child.ru_utime + child.ru_stime


def check(stage=None):
    awake = clock_gettime(CLOCK_UPTIME_RAW) - START["awake_anchor"]
    cap = START["stage0_seconds"] if stage == 0 else START["hard_awake_seconds"]
    if awake >= cap:
        raise TimeoutError(f"Stage {stage} hit its {cap}-second awake limit")
    return awake


def checkpoint(event, stage, **fields):
    awake = check(stage)
    free = disk_usage(".").free
    if free < 6 * 1024**3:
        raise OSError(f"Only {free} bytes free. The stop threshold is 6 GiB.")
    cpu = cpu_now()
    row = dict(event=event, stage=stage, utc=datetime.now(timezone.utc).isoformat(),
               awake_seconds=round(awake, 3), disk_free_bytes=free,
               this_invocation_cpu_seconds=round(cpu, 6), **fields)
    with (OUT / "CLOCK.jsonl").open("a") as stream:
        stream.write(json.dumps(row, sort_keys=True) + "\n")


def cpu_limit():
    # Count CPU through each completed invocation, including its reaped helpers.
    spent = sum(r["this_invocation_cpu_seconds"] for r in clock_log() if r["event"].endswith("_complete"))
    remaining = int(START["cpu_seconds_limit"] - spent)
    if remaining <= 0:
        raise TimeoutError("Step 1874 CPU allowance spent")
    resource.setrlimit(resource.RLIMIT_CPU, (remaining, remaining))
