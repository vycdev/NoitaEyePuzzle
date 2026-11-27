"""Step 1901 awake-time and process-CPU receipts."""

from datetime import datetime, timezone
import json
from pathlib import Path
import resource
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/sharedsolve_1901_20261127"
WORK = OUT / "generated"
START = json.loads((OUT / "ss1901_START.json").read_text())
LOG = OUT / "ss1901_CLOCK.jsonl"
STAGE_START = time.clock_gettime(time.CLOCK_UPTIME_RAW)


def cpu(children=True):
    kinds = (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN) if children else (resource.RUSAGE_SELF,)
    return sum(use.ru_utime + use.ru_stime for use in map(resource.getrusage, kinds))


def prior_cpu():
    if not LOG.exists():
        return 0.0
    return sum(json.loads(line).get("command_cpu_seconds", 0) for line in LOG.read_text().splitlines())


PAST_CPU = prior_cpu()


def clock():
    now = time.clock_gettime(time.CLOCK_UPTIME_RAW)
    return dict(utc=datetime.now(timezone.utc).isoformat(),
                awake_seconds=round(now - START["awake_anchor"], 3),
                stage_awake_seconds=round(now - STAGE_START, 3),
                cumulative_cpu_seconds=round(PAST_CPU + cpu(), 5))


def check(stage_limit=12600):
    stamp = clock()
    if (stamp["awake_seconds"] >= START["awake_cap_seconds"] or
            stamp["stage_awake_seconds"] >= stage_limit):
        raise TimeoutError("Step or stage awake cap")
    if stamp["cumulative_cpu_seconds"] >= START["cpu_cap_seconds"]:
        raise TimeoutError("Step CPU cap")
    return stamp


def event(name, complete=False, **details):
    stamp = dict(event=name, **clock(), **details)
    if complete:
        stamp["command_cpu_seconds"] = round(cpu(), 5)
    with LOG.open("a") as stream:
        stream.write(json.dumps(stamp, sort_keys=True) + "\n")
    print(json.dumps(stamp, sort_keys=True), flush=True)
    return stamp


def write(path, value):
    temp = WORK / (path.name + ".tmp")
    temp.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")
    temp.replace(path)


def receipt(name, value):
    write(OUT / f"ss1901_{name}.json", value)
