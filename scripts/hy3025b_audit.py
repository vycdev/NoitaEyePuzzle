"""Record the puzzle search resource audit and verify sealed local artifacts."""
from pathlib import Path

from hy1497_io import pin, read, verify
from hy1497_run import published
import hy3025_eval as evaluator
import hy3025_run as launcher
from hy3025b_run import GIB, OUT, WORK, inputs, original_freeze, setup


def summarize_smoke(stage0, data):
    if not stage0["arms"]:
        return {}
    evaluator.WORK = WORK
    tag = "fi0"
    entry = data["cases"][tag]
    stats, pools, decisions, files = evaluator.evaluate("smoke_audit", tag, entry, stage0["arms"])
    results = evaluator.grade(stats, pools, decisions, launcher.answer(entry["answer"]))
    return launcher.checkpoint("SMOKE_GRADE", status="REPORT_ONLY", files=files, **results)


def main():
    setup()
    launcher.at_stage("CLOSEOUT")
    original_freeze()
    data = inputs()
    published(OUT / "STAGE0.json")
    stage0 = read(OUT / "STAGE0.json")
    for name in ("DEV_SEAL", "DEV_DECISIONS", "FRESH_PACKETS", "FRESH_SEAL", "FRESH_DECISIONS"):
        receipt = OUT / f"{name}.json"
        if receipt.exists():
            published(receipt)

    if not (OUT / "STAGE2.json").exists():
        grade = OUT / "STAGE1.json"
        reason = ("Stage 0 admitted no arm" if not stage0["admitted_arms"]
                  else "Development did not meet the primary gate")
        assert not grade.exists() or read(grade)["status"] != "PASS"
        launcher.checkpoint("STAGE2", status="CLOSED", reason=reason, solver_children=0)
    if stage0["arms"]:
        summarize_smoke(stage0, data)

    outputs = WORK / "outputs"
    timings = {path.stem.removesuffix(".timing"): read(path) for path in outputs.glob("*.timing.json")}
    assert all(row["reaped"] and row["free_bytes_before"] >= 6 * GIB for row in timings.values())
    gaps = {}
    for name, timing in timings.items():
        trace = read(verify(timing["rss_trace"])["path"])
        verify(timing["log"])
        gaps[name] = max((b[0] - a[0] for a, b in zip(trace, trace[1:])), default=0)
    memory_stops = [name for name, row in timings.items() if row["watchdog"] == "memory"]
    time_stops = [name for name, row in timings.items() if row["watchdog"] == "time"]
    search = {name: row for name, row in timings.items() if name.startswith(("smoke_", "dev_", "fresh_"))}
    dev = {name: row for name, row in search.items() if name.startswith("dev_")}
    folders = ("assets", "outputs", "preflight_path_retry", "fresh_solver", "fresh/sources")
    bulk_paths = [path for folder in folders for path in (WORK / folder).rglob("*") if path.is_file()]
    if (root_export := WORK / "root_export").exists():
        bulk_paths.append(root_export)
    bulk = [pin(path) for path in sorted(bulk_paths)]
    launcher.checkpoint("BULK_MANIFEST", status="PINNED", files=bulk,
                        reproduction=pin(OUT / "REPRODUCE.md"))
    launcher.checkpoint("CLOSEOUT", status="PASS", timed_and_reaped=len(timings),
                        initial_import_only_attempt=(pin(OUT / "PREFLIGHT_PATH_RETRY.json")
                                                     if (OUT / "PREFLIGHT_PATH_RETRY.json").exists() else None),
                        search_children=len(search), max_workers=2, eye_packets=0, frozen_bytes_verified=True,
                        minimum_free_before_child_bytes=min(row["free_bytes_before"] for row in timings.values()),
                        maximum_observed_sample_gap_seconds=max(gaps.values()),
                        sample_gaps_over_two_seconds={name: gap for name, gap in gaps.items() if gap > 2},
                        memory_stops=memory_stops, time_stops=time_stops,
                        dev_peak_rss_bytes=max((row["peak_rss_bytes"] for row in dev.values()), default=None),
                        search_awake_seconds=sum(row["awake_seconds"] for row in search.values()),
                        search_cpu_seconds=sum(row["cpu_seconds"] for row in search.values()))


if __name__ == "__main__":
    main()
