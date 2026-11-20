"""Check step 1521's solver accounting and pin its ignored artifacts."""
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from pr1521_run import GIB, OUT, ROOT, WORK, pin, read, runtime, setup


def audit():
    launches = sorted(WORK.rglob("launch.json"))
    children = [read(path.with_name("child.json")) for path in launches]
    assert all(row["reaped"] and row["free_bytes"] >= 6 * GIB for row in children)
    files = [path for path in sorted(WORK.rglob("*"))
             if path.is_file() and not path.name.endswith(".tmp") and path.name not in {".gitignore", "fresh_seed.json"}]
    manifest = OUT / "BULK_MANIFEST.json"
    rows = [dict(pin(path), path=str(path.relative_to(ROOT))) for path in files]
    runtime.write(manifest, dict(files=rows, reproduction=pin(OUT / "REPRODUCE.md"),
                                 prerequisites="Step 1512 lane-2 archive and its published FRESH receipts"))
    peak = max(children, key=lambda row: row["peak_rss_bytes"])
    wall = datetime.now(timezone.utc) - datetime.fromisoformat(read(OUT / "START.json")["utc"])
    runtime.checkpoint("CLOSEOUT", status="PASS", timed_children=len(children), all_reaped=True,
                       max_workers=2, peak_rss_bytes=peak["peak_rss_bytes"],
                       peak_child=Path(peak["cwd"]).name,
                       minimum_free_before_child_bytes=min(row["free_bytes"] for row in children),
                       watchdog_counts=dict(Counter(row["watchdog"] or "clean_exit" for row in children)),
                       wall_seconds=wall.total_seconds(),
                       bulk_manifest=pin(manifest))


if __name__ == "__main__":
    setup()
    audit()
