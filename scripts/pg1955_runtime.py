"""Clock and receipts for the bounded Noita offset-shift experiment."""

from time import process_time

from ft1578_runtime import ROOT, awake, environment, free_disk, read, utc, write

OUT = ROOT / "results/relabelshift_1955_20261127"
WORK = OUT / "generated"
LINK_FREEZE = OUT / "LINK_FREEZE.json"


def elapsed():
    return awake() - read(LINK_FREEZE)["start_awake_uptime_conservative"]


def tick():
    if elapsed() >= read(LINK_FREEZE)["hard_awake_seconds"]:
        raise TimeoutError("Step 1955 reached its 9,000-second awake cap")


def start(stage):
    environment(WORK)
    tick()
    checkpoint(f"{stage}_START", status="RUNNING", free_bytes=free_disk())


def checkpoint(stage, **fields):
    record = dict(utc=utc(), awake_seconds=round(elapsed(), 3),
                  cpu_seconds=round(process_time(), 6), **fields)
    write(OUT / f"{stage}.json", record)
    print(stage, record["status"], record["awake_seconds"], flush=True)
