"""Verify STYLEEN29 resource receipts and hash its ignored replay artifacts."""
from pathlib import Path

from se1468_runtime import GIB, OUT, WORK, begin, checkpoint, load, pin

REPLAY_STEPS = [
    "python -B scripts/se1468_replay.py",
    "python -B scripts/se1468_sources.py",
    "python -B scripts/se1468_sources.py select-archive",
    "python -B scripts/se1468_prepare.py",
    "python -B scripts/se1468_dev.py",
    "python -B scripts/se1468_run.py",
]


def close():
    begin("STAGE4")
    paths = [
        path for subdirectory in ("inputs", "outputs", "sources")
        for path in sorted((WORK / subdirectory).iterdir()) if path.is_file()
    ]
    paths += [path for name in ("dev_pools.json", "trace", "trace.cpp")
              if (path := WORK / name).is_file()]
    checkpoint("BULK_MANIFEST", status="HASHED", files=[pin(path) for path in paths],
               python="/Users/vycdev/eyeloop/venv/bin/python",
               commands=REPLAY_STEPS,
               prerequisites="Use a clean replay worktree and an initialized CLOCK_UPTIME_RAW start "
                             "receipt with this task's resource caps. Preserve the committed "
                             "DEV_RANGE_PROTOTYPE.json for the development replay. Archive byte "
                             "ranges and sampler seeds are in SOURCE_CELLS and PROTOCOL; verify "
                             "the solver and table hashes in PINS. Runtime streams can vary with load.",
               dependencies=["macOS arm64", "Python 3.12 and NumPy", "1457 F1 binary",
                             "1412 order-four and five-gram tables", "two named local Noita archives",
                             "opened local 29-card certificate streams",
                             "clang++ for the optional pilot ancestry diagnostic"])
    timings = [load(path) for path in sorted((WORK / "outputs").glob("*.timing.json"))]
    floor = min(row["free_bytes_before"] for row in timings)
    assert floor >= 6 * GIB and all(row["reaped"] for row in timings)
    checkpoint("STAGE4", status="HASHED_AND_REAPED", child_count=len(timings),
               min_launch_free_bytes=floor, max_rss_bytes=max(row["peak_rss_bytes"] for row in timings),
               reaped=len(timings),
               watchdogs={row["tag"]: row["watchdog"] for row in timings if row["watchdog"]},
               staged_budget_script="scripts/check_artifact_budget.py",
               bulk=pin(OUT / "BULK_MANIFEST.json"))


if __name__ == "__main__":
    close()
