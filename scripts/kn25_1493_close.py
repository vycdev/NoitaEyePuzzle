"""Write a compact resource audit and a manifest of ignored puzzle artifacts."""
from pathlib import Path

from kn25_1493_run import environment
from kn25_1493_watch import OUT, WORK, checkpoint
from sc1409_replay_io import pin, read, write


def close():
    environment()
    outputs = WORK / "outputs"
    runs = []
    declined = []
    for path in sorted(outputs.glob("*.timing.json")):
        timing = read(path)
        name = path.name.removesuffix(".timing.json")
        if timing.get("reaped"):
            runs.append(dict(name=name, **timing))
        else:
            assert timing["status"] == "NOT_LAUNCHED"
            declined.append(dict(name=name, **timing))
    directories = ("inputs", "outputs", "answers", "assets", "fresh", "fresh_solver")
    files = [p for name in directories for p in (WORK / name).rglob("*") if p.is_file()]
    files.extend(p for p in (WORK / "root_export", WORK / "fresh_candidates.json") if p.is_file())
    write(OUT / "BULK_MANIFEST.json", dict(files=[pin(path) for path in sorted(files)]))
    assert runs
    checkpoint("CLOSEOUT", status="COMPLETE", children=len(runs), reaped=len(runs), declined=declined,
               max_solver_workers=2, min_launch_free_bytes=min(row["free_bytes_before"] for row in runs),
               peak_rss_bytes=max(row["peak_rss_bytes"] for row in runs),
               watchdog_stops=[dict(name=row["name"], reason=row["watchdog"], peak_rss_bytes=row["peak_rss_bytes"])
                               for row in runs if row["watchdog"]],
               timing_pins=[pin(outputs / (row["name"] + ".timing.json")) for row in runs],
               cpu_seconds=sum(row["cpu_seconds"] for row in runs))


if __name__ == "__main__":
    close()
