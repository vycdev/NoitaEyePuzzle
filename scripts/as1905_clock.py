"""Per-stage awake time and cumulative CPU receipts for the arc puzzle experiment."""

from datetime import datetime, timezone
import json
from pathlib import Path
import resource
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/arcsolve_1905_20261127"
WORK = OUT / "generated"
CLOCK = OUT / "as1905_CLOCK.jsonl"
START = json.loads((OUT / "as1905_START.json").read_text())
PAST_CPU = sum(item.get("command_cpu_seconds", 0) for item in
               map(json.loads, CLOCK.read_text().splitlines())) if CLOCK.exists() else 0.0
STAGE_START = time.clock_gettime(time.CLOCK_UPTIME_RAW)


def cpu():
    usage = (resource.getrusage(kind) for kind in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN))
    return sum(u.ru_utime + u.ru_stime for u in usage)


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW) - START["awake_origin"]


def check(stage_cap=None):
    if awake() >= START["awake_cap"]:
        raise TimeoutError("Overall awake cap")
    if PAST_CPU + START["setup_cpu_allowance"] + cpu() >= START["cpu_cap"]:
        raise TimeoutError("Overall CPU cap")
    if stage_cap is not None:
        if time.clock_gettime(time.CLOCK_UPTIME_RAW) - STAGE_START >= stage_cap:
            raise TimeoutError("Stage awake cap")


def event(name, complete=False, **details):
    item = dict(event=name, utc=datetime.now(timezone.utc).isoformat(),
                awake_seconds=round(awake(), 3), metered_cpu_seconds=round(PAST_CPU + cpu(), 6),
                **details)
    if complete:
        item["command_cpu_seconds"] = round(cpu(), 6)
    with CLOCK.open("a") as stream:
        print(json.dumps(item, sort_keys=True), file=stream)
    print(json.dumps(item, sort_keys=True), flush=True)


def write(path, value):
    temporary = WORK / f"{path.name}.tmp"
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
    temporary.replace(path)
