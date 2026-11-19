"""Hash task-local bulk artifacts and publish only the step's tracked files."""
from pathlib import Path
import shutil
import sys

from dl1457_runtime import GIB, BUILD, OUT, WORK, begin, checkpoint, elapsed, git, load, pin, publish

REPORT = Path("notes/DECKLADDER2_20261119.md")
PENDING = Path("notes/pending/step1457_IDEAS_ROWS.md")


def manifest():
    roots = (WORK / "inputs", WORK / "outputs", BUILD)
    files = sorted(path for root in roots for path in root.iterdir()
                   if path.is_file() and path.name != ".gitignore")
    controls = [load(path) for path in sorted((WORK / "outputs").glob("*.timing.json"))]
    launch_rows = [load(path) for path in sorted((WORK / "outputs").glob("*.launch.json"))]
    assert len(controls) == len(launch_rows)
    assert {row["tag"] for row in controls} == {row["tag"] for row in launch_rows}
    assert all(row["reaped"] and row["free_bytes_before"] >= 6 * GIB for row in controls)
    build = load(OUT / "BUILDS.json")
    return checkpoint(
        "BULK_MANIFEST", status="COMPLETE", files=[pin(path) for path in files],
        children=len(controls), minimum_prelaunch_free_bytes=min(row["free_bytes_before"] for row in controls),
        largest_child_rss_bytes=max(row["peak_rss_bytes"] for row in controls),
        watchdog_stops={row["tag"]: row["watchdog"] for row in controls if row["watchdog"]},
        rebuild=[dict(patch=f"patch -s -o {output} {source} -i \"$PWD/{patch}\"",
                      compile=build["timing"][tag]["argv"])
                 for tag, source, output, patch in [
                     ("build_frontier", "generated/wm1439/wm1439.cpp", BUILD/"dlb1457.cpp",
                      "scripts/dl1457_frontier.patch"),
                     ("build_tie", "generated/tt1443/tt1443.cpp", BUILD/"tt1457.cpp",
                      "scripts/dl1457_tie_range.patch")]],
        regeneration=dict(python="/Users/vycdev/eyeloop/venv/bin/python",
                          replay="python -B scripts/dl1457_replay.py replay",
                          generate_validate_and_publish="python -B scripts/dl1457_ladder.py stage2",
                          timed_ladder="python -B scripts/dl1457_ladder.py stage3",
                          note="Use a fresh task-local run clock and empty output files for a reproduction. Timed stop counts can vary. Per-child exact commands and cap settings are pinned here."))


def closeout():
    begin("STAGE4")
    assert REPORT.is_file() and PENDING.is_file()
    bulk = manifest()
    checkpoint("STAGE4", status="COMPLETE", report=pin(REPORT), pending=pin(PENDING), bulk=pin(OUT / "BULK_MANIFEST.json"))
    paths = [REPORT, PENDING, *sorted(Path("scripts").glob("dl1457_*"))]
    paths += sorted(OUT.glob("*.json")) + sorted(OUT.glob("*.md"))
    revision = publish("Report DECKLADDER2 same-state frontier replay and ladder", paths)
    assert not git("status", "--porcelain").stdout
    print(f"Published {revision}; {elapsed():.1f} awake seconds; {shutil.disk_usage(WORK).free/GIB:.2f} GiB free.",
          flush=True)


if __name__ == "__main__":
    if sys.argv[1:] != ["publish"]:
        raise SystemExit("Run with publish after writing the report and pending rows")
    closeout()
