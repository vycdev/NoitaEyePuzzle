"""Summarize owned child costs and retain the puzzle replay inputs."""
from ss1691_runtime import (ASSETS, EVALUATOR, INPUTS, NATIVE, OUT, PYTHON, ROOT, RUNS, TMP, WORK,
                            awake, checkpoint, hard_end, longjob, pin, read, setup, write)

GIB = 1 << 30


def close():
    setup()
    job = longjob()
    paths = sorted(p for p in WORK.rglob("*") if p.is_file())
    timings = [read(path) for path in paths if path.name.endswith(".timing.json")]
    solver_timings = [row for row in timings if row["label"].startswith(("P", "R", "stock", "43-", "smoother"))]
    totals = dict(owned_children=len(timings), supervised_child_cpu_seconds=sum(row["cpu_seconds"] for row in timings),
                  supervised_child_awake_seconds=sum(row["awake_seconds"] for row in timings),
                  max_child_peak_rss_bytes=max((row["peak_rss_bytes"] for row in timings), default=0),
                  max_sampled_child_threads=max((row["peak_sampled_threads"] for row in timings), default=0),
                  max_sampled_solver_threads=max((row["peak_sampled_threads"] for row in solver_timings), default=0),
                  watchdog_counts={kind: sum(row["watchdog"] == kind for row in timings)
                                   for kind in sorted({row["watchdog"] for row in timings if row["watchdog"]})},
                  attempted_children=timings)
    before = sum(path.stat().st_size for path in paths)
    removed = []
    if before > GIB:
        disposable = [path for path in paths if (
            path.is_relative_to(TMP) and path.name.endswith((".export.json", ".prefix.txt"))
        ) or (path.is_relative_to(RUNS) and path.name == "stock-clauses.jsonl")]
        for path in sorted(disposable, key=lambda path: path.stat().st_size, reverse=True):
            if before - sum(row["bytes"] for row in removed) <= GIB:
                break
            removed.append(pin(path))
            path.unlink()
    paths = sorted(p for p in WORK.rglob("*") if p.is_file())
    kept = [pin(path) for path in paths if path.is_relative_to(INPUTS) or path.is_relative_to(EVALUATOR)
            or path.is_relative_to(ASSETS) or path.is_relative_to(WORK / "sources")
            or path.name in {"proposal.json", "soft.txt", "rank.txt", "opened-ranks.txt", "decision.json"}
            or path.suffix == ".json" and path.is_relative_to(RUNS) and not path.name.endswith(".timing.json")
            or path.is_relative_to(WORK / "long") and path.suffix in {".json", ".jsonl"}
            and not path.name.endswith(".timing.json")]
    regeneration = dict(python=str(PYTHON), dependencies="Pinned source/solver paths in FREEZE.json. "
                        "The 1665 opened packet and evaluator key are copied read-only from lane 1. "
                        "New plants use public editions and seed receipts in each input manifest.",
                        source_fetch_environment=dict(NO_PROXY="*", no_proxy="*"),
                        native_command=["clang++", "-O3", "-std=c++17", "scripts/ss1686_round.cpp",
                                        "-o", str(NATIVE.relative_to(ROOT))],
                        commands=[[str(PYTHON), "-B", f"scripts/{script}", *args]
                                  for script, args in (("ss1691_preflight.py", ()),
                                                       ("ss1691_run.py", ("pilot",)),
                                                       ("ss1691_run.py", ("prepare-panel",)),
                                                       ("ss1691_run.py", ("panel",)))],
                        replay_command=[str(PYTHON), "-B", "-c",
                                        "import sys; sys.path.insert(0,'scripts'); "
                                        "from nj1606_common import replay; from ft1578_runtime import read; "
                                        "print(replay(read(sys.argv[1]),read(sys.argv[2])['certificate']['witness'],"
                                        "'L1249'))", "<solver-input.packet.json>", "<arm-snapshot.json>"])
    write(OUT / "REPLAY_MANIFEST.json", dict(kept_files=kept, regeneration=regeneration, removed=removed))
    return checkpoint("CLOSEOUT", status="COMPLETE" if awake() < hard_end() else "HARD_LIMIT_REACHED",
                      long_job_grade=job.get("grade", job["status"]), initial_bulk_bytes=before,
                      retained_bytes=sum(path.stat().st_size for path in paths),
                      retained_files=len(paths), removed_bytes=sum(row["bytes"] for row in removed), **totals)


if __name__ == "__main__":
    close()
