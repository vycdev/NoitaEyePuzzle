"""Pin the ignored CLAUSE43 files and summarize the one-worker supervision."""
from importlib.metadata import version
from pathlib import Path
import sys
import time

from cq1429_gate import JOB, check_gate, status
from cq1429_runtime import OUT, WORK, awake, checkpoint, configure, deadline
from sc1409_replay_io import pin, read


def monitor_gate():
    line = status()
    checkpoint("GATE_WAIT_START", status=line)
    stop = deadline() - 500
    active = (f"long job: {JOB} running,", f"long job: {JOB} starting,")
    while line.startswith(active) and awake() < stop:
        time.sleep(min(60, max(0, stop - awake())))
        line = status()
    check_gate("WAIT_END")
    checkpoint("GATE_WAIT_END", status=line, time_reserve_seconds=deadline() - awake())


def archive():
    check_gate("CLOSEOUT")
    receipts = [read(p) for p in sorted((WORK / "outputs").glob("*.timing.json"))]
    needs = [row["tag"] for row in receipts if not row["reaped"]]
    if needs:
        raise RuntimeError(f"Unreaped own child receipts: {needs}")
    minimum = min((row["free_bytes_before"] for row in receipts), default=None)
    maximum = max((row["peak_rss_bytes"] for row in receipts), default=None)
    roots = ("inputs", "assets", "stock", "outputs")
    files = [pin(path) for folder in roots for path in sorted((WORK / folder).iterdir())
             if path.is_file() and path.suffix != ".pyc"]
    checkpoint("BULK_MANIFEST", files=files,
               python=sys.version.split()[0], pysat=version("python-sat"), numpy=version("numpy"),
               rebuild="/Users/vycdev/eyeloop/venv/bin/python -B scripts/cq1429_run.py 0 1 2 3",
               dependencies="Pinned local step 1413, 1420, 1424 and 1425 revealed practice inputs, "
                            "frozen language assets, Apple clang++ and macOS libproc",
               seeds=dict(sat=1409, inherited_practice=[1315001, 1315004], inherited_null=1424099),
               commands=[row["command"] for row in receipts])
    checkpoint("CLOSEOUT", status="ALL_OWN_CHILDREN_REAPED", child_count=len(receipts),
               lowest_prelaunch_free_bytes=minimum, highest_child_rss_bytes=maximum,
               child_watchdogs={row["tag"]: row["watchdog"] for row in receipts if row["watchdog"]},
               synthetic_only=True, actual_input_runs=0, fresh_gate_credit=0)


if __name__ == "__main__":
    configure()
    if sys.argv[1:] == ["wait-gate"]:
        monitor_gate()
    else:
        archive()
