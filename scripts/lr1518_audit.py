"""Summarize the compiled-window controls from receipts and hash owned bulk."""
from pathlib import Path
from statistics import median

from lr1518_runtime import OUT, ROOT, WORK, checkpoint, pin, read, setup, write


def describe(values):
    values = list(values)
    return dict(minimum=min(values), median=median(values), maximum=max(values)) if values else None


def audit():
    stage0 = read(OUT / "STAGE0.json")
    controls = read(OUT / "STAGE1.json")
    timing = [*stage0["workers"]]
    retired = WORK / "provisional/compiled-child.json"
    if retired.exists():
        timing.append(read(retired))
    arms = {}
    for name, arm in controls["arms"].items():
        rows = arm["rows"]
        timing.extend(row["worker"] for row in rows)
        cnf = [r["metrics"]["cnf"] for r in rows if "cnf" in r["metrics"]]
        propagation = [r["metrics"]["propagation"] for r in rows if "propagation" in r["metrics"]]
        arms[name] = dict(hits=arm["hit_count"], queries=arm["attempted"],
                          seconds_to_first=describe(r["seconds"] for r in rows if r["status"] == "hit"),
                          build_seconds=describe(r["metrics"]["build_seconds"] for r in rows
                                                 if "build_seconds" in r["metrics"]),
                          cnf={metric: describe(row[metric] for row in cnf)
                               for metric in ("variables", "clauses", "literals")},
                          free_key_rows=describe(row["free_key_rows"] for row in propagation),
                          free_reset_slots=describe(row["free_reset_slots"] for row in propagation),
                          fixed_deck_slots=describe(row["fixed_deck_slots"] for row in propagation),
                          conflict_snapshots=describe(v for v in arm["capped_conflicts"] if v is not None),
                          maximum_query_worker_seconds=max(r["worker"]["awake_seconds"] for r in rows))
    assert all(row["reaped"] for row in timing)
    outcome = {"STAGE2": "WITHHELD_BY_STAGE1", "STAGE3": "WITHHELD_BY_STAGE1",
               "STAGE4": "WITHHELD_BY_STAGE1"} if controls["status"].startswith("STOP") else {}
    for stage in ("STAGE2", "STAGE3", "STAGE4"):
        path = OUT / f"{stage}.json"
        if path.exists():
            outcome[stage] = read(path)["status"]
    timed = {r["pid"]: r for r in timing}
    checkpoint("CLOSEOUT", status="COMPLETE", stages=outcome, arms=arms,
               max_captured_rss_bytes=max(r["peak_rss_bytes"] for r in timed.values()),
               min_worker_launch_disk_bytes=min(r["free_bytes"] for r in timed.values()),
               verified_reaped_timing_receipts=len(timed), all_matched_workers_reaped=True,
               provisional_legacy_final_rss_recorded=False if retired.exists() else None,
               inputs_used=[pin(OUT / f"{name}.json") for name in
                            ("START", "STAGE0", "CONTROLS_PLAN", "STAGE1")])
    files = sorted(
        p for p in WORK.rglob("*")
        if p.is_file() and not ({".gitignore", "tmp", "cache", "evaluator"} & set(p.relative_to(WORK).parts))
    )
    write(OUT / "BULK_MANIFEST.json", dict(
        root=str(WORK.relative_to(ROOT)),
        files=[dict(pin(p), path=str(p.relative_to(ROOT))) for p in files],
        reproduction="results/localrepair25b_1518_20261120/REPRODUCE.md"
    ))


if __name__ == "__main__":
    setup()
    audit()
