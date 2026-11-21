"""Account for SEEDPORT29's owned children and repository-local practice receipts."""
import shutil

from sc1409_replay_io import pin, read
from sd1540_watch import GIB, OUT, WORK, awake, checkpoint, configure, start_clock


def close():
    now = awake()
    assert now < start_clock() + 12600, "Run reached the hard awake cap"
    checkpoint("CLOSEOUT_START", status="RUNNING")
    outputs = WORK / "outputs"
    timings = [read(path) for path in sorted(outputs.glob("*.timing.json"))]
    assert len(timings) == len(list(outputs.glob("*.launch.json")))
    assert all(row["reaped"] and row["free_bytes_before"] >= 6 * GIB for row in timings)

    raw_files = sorted(outputs.glob("*.json"))
    logs = sorted(outputs.glob("*.log"))
    dumps = [path for sub in ("cache", "tmp") for path in (WORK / sub).rglob("*") if path.is_file()]
    total = sum(path.stat().st_size for path in (*raw_files, *logs, *dumps))
    removed = []
    if total > GIB:
        for path in (*logs, *dumps):
            removed.append(pin(path))
            path.unlink()
    retained = [pin(path) for path in sorted(WORK.rglob("*")) if path.is_file()]
    assert (OUT / "VERDICT.json").is_file()
    assert awake() < start_clock() + 12600, "Closeout reached the hard awake cap"
    checkpoint("CLOSEOUT", status="DONE", all_children_reaped=True, children=len(timings),
               lowest_launch_free_bytes=min(row["free_bytes_before"] for row in timings),
               peak_rss_bytes=max(row["peak_rss_bytes"] for row in timings),
               output_log_and_dump_bytes_before=total, retained_bytes=sum(row["bytes"] for row in retained),
               removed=removed, retained=retained, end_free_bytes=shutil.disk_usage(WORK).free,
               verdict=pin(OUT / "VERDICT.json"))


if __name__ == "__main__":
    configure()
    close()
