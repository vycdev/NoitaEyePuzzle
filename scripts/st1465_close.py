"""Inventory task artifacts, check staged changes and publish the report."""
from pathlib import Path
import sys

from st1465_runtime import GIB, OUT, WORK, begin, checkpoint, elapsed, git, load, pin, publish

REPORT = Path("notes/STYLETRANS29_20261119.md")
PENDING = Path("notes/pending/step1465_IDEAS_ROWS.md")


def manifest():
    paths = [path for folder in ("sources", "inputs", "evaluator", "outputs")
             for path in sorted((WORK / folder).glob("*")) if path.is_file()]
    paths += [path for name in ("trace.cpp", "trace") if (path := WORK / name).exists()]
    runs = [load(path) for path in paths if path.name.endswith(".timing.json")]
    launches = [load(path) for path in paths if path.name.endswith(".launch.json")]
    assert {run["tag"] for run in runs} == {run["tag"] for run in launches}
    assert len(runs) == len(launches) and all(run["reaped"] and run["free_bytes_before"] >= 6 * GIB
                                            for run in runs)
    release = OUT / "INPUT_PUBLICATION.json"
    reproduction = dict(
        python="/Users/vycdev/eyeloop/venv/bin/python",
        commands=[
            "mkdir -p results/styletrans29_1465_20261119",
            "~/eyeloop/venv/bin/python -B -c 'import datetime,json,pathlib,shutil,time; "
            "p=pathlib.Path(\"results/styletrans29_1465_20261119/START.json\"); "
            "clock=time.clock_gettime(time.CLOCK_UPTIME_RAW); "
            "json.dump(dict(start_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), "
            "start_awake=clock, first_free_bytes=shutil.disk_usage(p.parent).free, "
            "limit_seconds=12600, worker_slots=2),p.open(\"x\"))'",
            "~/eyeloop/venv/bin/python -B scripts/st1465_replay.py",
            "~/eyeloop/venv/bin/python -B scripts/st1465_prepare.py prepare",
            "~/eyeloop/venv/bin/python -B scripts/st1465_run.py run",
        ],
        dependency_pins=str(OUT / "PINS.json"),
        seeds_framing_and_download=str(OUT / "PROTOCOL.json"),
        source_identity=str(OUT / "SOURCE_RESERVATION.json"),
        source_inputs="Read-only WAK path and pinned Finnish edition URL in SOURCE_RESERVATION.json",
        instructions="Use a clean separate checkout at the parent of the first STYLETRANS29 freeze. "
                     "Copy the final st1465 scripts and pinned historical assets. Install NumPy, rg and clang++ "
                     "as dependencies for the reproduction. Run against an isolated origin with an empty "
                     "generated/st1465 tree. "
                     "Prepare uses a hash-checked public download. The original recovery was only for the empty "
                     "seal from the first HTTP 503s. Each native invocation and cap is in the timing receipts. "
                     "Timed output sizes and counts can vary.")
    if release.exists():
        reproduction["published_input_seal"] = load(release)["revision"]
    return checkpoint("BULK_MANIFEST", status="COMPLETE", files=[pin(path) for path in sorted(paths)],
                      launches=len(launches), solver_children=sum(run["tag"] != "build_trace" for run in runs),
                      minimum_prelaunch_free_bytes=min((run["free_bytes_before"] for run in runs), default=None),
                      largest_child_rss_bytes=max((run["peak_rss_bytes"] for run in runs), default=None),
                      watchdog_stops={run["tag"]: run["watchdog"] for run in runs if run["watchdog"]},
                      reproduction=reproduction)


def close():
    if not (OUT / "STAGE4_START.json").exists():
        begin("STAGE4")
    assert REPORT.is_file() and PENDING.is_file()
    manifest()
    checkpoint("STAGE4", status="COMPLETE", report=pin(REPORT), pending=pin(PENDING),
               bulk=pin(OUT / "BULK_MANIFEST.json"))
    paths = [REPORT, PENDING, *sorted(Path("scripts").glob("st1465_*.py")), *sorted(OUT.glob("*.json"))]
    revision = publish("Report STYLETRANS29 transfer on held-out text styles", paths)
    assert not git("status", "--porcelain").stdout
    print(f"Published {revision} at {elapsed():.1f} awake seconds", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] != ["publish"]:
        raise SystemExit("Use publish once the report and pending rows are written")
    close()
