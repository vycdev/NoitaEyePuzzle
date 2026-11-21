"""Summarize child safety receipts and remove regenerable FASTEP29 bulk."""
from pathlib import Path

from fp1545_watch import OUT, WORK, checkpoint, configure
from sc1409_replay_io import pin, read


def close():
    outputs = WORK / "outputs"
    files = sorted(outputs.glob("*.timing.json"))
    launches = sorted(outputs.glob("*.launch.json"))
    timings = [read(path) for path in files]
    assert len(timings) == len(launches)
    assert all(row["reaped"] for row in timings)
    assert all(row["free_bytes_before"] >= 6 << 30 for row in timings)
    solver_rows = [row for row in timings if any(path.endswith("/fp1545_worker.py") for path in row["command"])]
    stages = {}
    for number in range(5):
        path = OUT / f"STAGE{number}.json"
        if path.exists():
            stages[path.stem] = read(path)["status"]
    large = sorted(p for p in WORK.rglob("*") if p.is_file() and p.stat().st_size > 1 << 30)
    assert not large, large
    candidate = read(OUT / "STAGE2.json").get("candidate") if (OUT / "STAGE2.json").exists() else None
    keep = {Path(candidate["module"]["path"])} if candidate else set()
    if candidate and candidate["kind"] == "pgo-lto":
        keep.add(Path(read(OUT / "TRAINING.json")["profile"]["path"]))
    removed = []
    targets = [outputs / "raw.clauses", WORK / "native"]
    for root in targets:
        if root.is_file():
            removed.append(pin(root))
            root.unlink()
        elif root.is_dir():
            files = [path for path in root.rglob("*") if path.is_file() and path not in keep]
            removed.append(dict(path=str(root), files=len(files), bytes=sum(p.stat().st_size for p in files)))
            for path in files:
                path.unlink()
            for path in sorted(root.rglob("*"), key=lambda p: len(p.parts), reverse=True):
                if path.is_dir() and not any(path.iterdir()):
                    path.rmdir()
    remaining = [p for p in WORK.rglob("*") if p.is_file()]
    checkpoint("CLOSEOUT", status="AUDITED", stages=stages, total_children=len(timings),
               solver_children=len(solver_rows), all_children_reaped=True,
               max_solver_threads=max((row["max_threads"] for row in solver_rows), default=0),
               solver_watchdogs=[dict(command=row["command"], watchdog=row["watchdog"])
                                 for row in solver_rows if row["watchdog"]],
               max_solver_rss_bytes=max((row["peak_rss_bytes"] for row in solver_rows), default=0),
               min_disk_bytes=min((row["free_bytes_before"] for row in timings), default=None),
               removed=removed, retained_build=[pin(p) for p in sorted(keep)],
               retained_bytes=sum(p.stat().st_size for p in remaining),
               retained="Compact child traces, pools, replay witnesses and accepted build for follow-up timing audit.",
               original_awake_cap=read(OUT / "START.json")["cap_seconds"])


if __name__ == "__main__":
    configure()
    close()
