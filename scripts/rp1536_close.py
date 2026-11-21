"""Keep replayable compressed Noita witnesses and clear this step's scratch."""
import gzip
import json
import shutil

from rp1536_common import OUT, ROOT, WORK, checkpoint, pin, read, setup, watch, write


def close():
    setup()
    assert (OUT / "STAGE2.json").is_file()
    timings = [read(path) for path in (WORK / "outputs").glob("*.timing.json")]
    assert timings and all(row["reaped"] for row in timings)
    stage = read(OUT / "STAGE1.json")
    bounded = (stage.get("strengthens") or {}).get("arms", {})
    nested = [row for row in bounded.values() if row.get("children_reaped") is not None]
    assert all(row["calls"] == row["children_reaped"] for row in nested)
    excluded = OUT / "STRENGTHEN_TIMING_CORRECTION.json"
    excluded_children = len(read(excluded)["excluded_snapshots"]) if excluded.is_file() else 0
    files = []
    for path in sorted((WORK / "retained").glob("*.json.gz")):
        rows = json.loads(gzip.decompress(path.read_bytes()))
        assert rows and path.stat().st_size < watch.GIB
        files.append(dict(pin(path.relative_to(ROOT)), certificates=len(rows)))
    assert not set((WORK / "retained").iterdir()) - {ROOT / row["path"] for row in files}
    manifest = dict(files=files, certificates=sum(row["certificates"] for row in files),
                    bytes=sum(row["bytes"] for row in files),
                    regeneration="Follow PLAN.md for the frozen inputs, worker commands and timed rerun.",
                    format="gzip JSON list of physical witnesses with timings and text SHA-256")
    write(OUT / "BULK_MANIFEST.json", manifest)

    large = []
    removed = 0
    for name in ("answers", "assets", "cache", "inputs", "outputs", "tmp", "roots.json"):
        path = WORK / name
        for child in path.rglob("*") if path.is_dir() else (path,):
            if child.is_file() and not child.is_symlink():
                size = child.stat().st_size
                removed += size
                if size > watch.GIB:
                    large.append(str(child.relative_to(WORK)))
        if path.is_dir():
            shutil.rmtree(path)
        elif path.exists():
            path.unlink()
    (WORK / "tmp").mkdir()
    checkpoint("CLOSEOUT", status="DONE", all_reaped=True, recorded_supervised_children=len(timings),
               reaped_row_children=sum(row["children_reaped"] for row in nested),
               row_time_watchdogs=sum(row["child_stops"].get("TIME", 0) for row in nested),
               row_memory_watchdogs=sum(row["child_stops"].get("MEMORY", 0) for row in nested),
               stopped_excluded_callback_children=excluded_children,
               child_awake_seconds=sum(row["awake_seconds"] for row in timings),
               peak_rss_bytes=max([row["peak_rss_bytes"] for row in timings] +
                                  [row["peak_child_rss_bytes"] for row in nested]),
               minimum_free_bytes=min(row["free_bytes_before"] for row in timings),
               time_watchdogs=sum(row["watchdog"] == "time" for row in timings),
               memory_watchdogs=sum(row["watchdog"] == "memory" for row in timings),
               removed_bytes=removed, removed_over_one_gib=large,
               retained_files=len(files), retained_certificates=manifest["certificates"])


if __name__ == "__main__":
    close()
