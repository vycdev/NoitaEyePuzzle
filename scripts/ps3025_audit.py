"""Check worker accounting and hash the owned experiment files."""
import hy1497_run as hybrid
from hy1497_io import pin, read, verify
from ps3025_common import OUT, WORK, checkpoint, setup


def audit():
    checkpoint("CLOSEOUT_START", status="RUNNING")
    for phase in ("PILOT", "DEV", "FRESH"):
        decision = OUT / f"{phase}_DECISIONS.json"
        if decision.is_file():
            hybrid.published(decision)
    for path in ("PILOT_POOLS.json", "DEV_POOLS.json", "FRESH_PACKETS.json"):
        path = OUT / path
        if path.is_file():
            hybrid.published(path)

    outputs = WORK / "outputs"
    timings = {path.name.removesuffix(".timing.json"): read(path)
               for path in sorted(outputs.glob("*.timing.json"))}
    assert all(row["reaped"] and row["free_bytes_before"] >= 6 * (1 << 30)
               for row in timings.values())
    for row in timings.values():
        verify(row["log"])
        verify(row["rss_trace"])
    owned = [path for folder in ("outputs", "inputs", "fresh", "fresh_solver")
             for path in (WORK / folder).rglob("*") if path.is_file() and not path.name.endswith(".tmp")]
    manifest = checkpoint("BULK_MANIFEST", status="PINNED", files=[pin(path) for path in sorted(owned)],
                          reproduction=pin(OUT / "REPRODUCE.md"))
    return checkpoint("CLOSEOUT", status="PASS", solver_children=len(timings),
                      reaped=sum(row["reaped"] for row in timings.values()), max_workers=2, eye_packets=0,
                      peak_rss_bytes=max((row["peak_rss_bytes"] for row in timings.values()), default=None),
                      minimum_free_before_child_bytes=min(
                          (row["free_bytes_before"] for row in timings.values()), default=None),
                      memory_stops=[name for name, row in timings.items() if row["watchdog"] == "memory"],
                      time_stops=[name for name, row in timings.items() if row["watchdog"] == "time"],
                      counts_by_child={name: dict(awake_seconds=row["awake_seconds"],
                                                 peak_rss_bytes=row["peak_rss_bytes"],
                                                 watchdog=row["watchdog"])
                                       for name, row in timings.items()},
                      bulk_files=len(manifest["files"]))


if __name__ == "__main__":
    setup()
    audit()
