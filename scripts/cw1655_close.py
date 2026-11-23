"""Build compact closure and retention receipts for the step 1655 panel."""
from argparse import ArgumentParser

from cw1655_run import OUT, ROOTS, WORK, checkpoint, resources
from fm1577_common import read
from gp1581_runtime import pin


def forecast(run):
    raw = run["detail"]
    prep = raw.get("filters", {}).get("seconds_from_start")
    opened = run["open_leaves"]
    if prep is None or opened is None:
        return dict(open_leaves=opened, measured_rate=None, additional_seconds=None,
                    total_seconds=None, reason="No completed split")
    exposure = max(0., run["dispatch_seconds"] - prep)
    closures = raw["sat_refutations"]
    closure_count = sum(row["newly_closed"] for row in closures)
    rate = closure_count / exposure if exposure > 0 else None
    last = max((row["elapsed_seconds"] for row in closures), default=prep)
    tail = max(0., run["dispatch_seconds"] - last)
    # Reuse the slower of average observed throughput and one closure per tail window.
    per_leaf = max(exposure / closure_count, tail) if closure_count else None
    extra = opened * per_leaf if per_leaf is not None else None
    return dict(open_leaves=opened, sat_leaves_closed=closure_count, exposure_seconds=exposure,
                measured_rate=rate, no_closure_tail_seconds=tail, per_leaf_seconds=per_leaf,
                additional_seconds=extra, total_seconds=run["dispatch_seconds"] + extra
                if extra is not None else None,
                fallback_seconds=run["dispatch_seconds"] + opened * exposure
                if closure_count == 0 else None)


def duration(seconds):
    return f"{seconds / 3_600:.2f} h" if seconds is not None else "Unmeasured"


def proposal(runs):
    capped = {root: forecast(run) for root, run in runs.items() if run["status"] == "TIME_CAP"}
    if not capped:
        return
    receipt = checkpoint("CLOSURE_FORECAST", status="UNSUBMITTED", roots=capped,
                         basis="first completed split to cap; rate counts new SAT-refuted leaves only")
    grid = []
    for root, row in capped.items():
        rate = row["measured_rate"]
        if rate is None:
            rate_text = "Unmeasured"
        else:
            rate_text = f"{rate * 3600:.2f} leaves/h"
        grid.append(f"| {root} | {row['open_leaves']} | {rate_text} | "
                    f"{duration(row['total_seconds'])} | {duration(row.get('fallback_seconds'))} |")
    report = """# Unsubmitted width-five long-job proposal

Keep the same 29 cards, floor readers, 1,027 supplied letters and recorded split coordinates. Use one solver worker. Extend the allowance per surviving leaf while keeping exact physical replay. Checkpoint open leaves and checked witnesses as the solver proceeds. To exhaust a root, classify every leaf by a verified witness or an exact refutation.

| Practice root | Open leaves | Measured post-filter SAT closure rate | Projected serial time, including observed work | Scenario if no closure was observed |
| --- | ---: | ---: | ---: | ---: |
""" + "\n".join(grid) + """

The projection charges all measured work, then estimates time per open leaf from the slower of the measured mean and one closure per elapsed interval since the last closure. If no SAT closure was observed, the scenario budgets a full observed SAT interval per open leaf. That scenario has no measured rate behind it. Leaves that survived are selected for difficulty, so any estimate can be low and supplies no upper bound. Exact coverage held by an incrementally learned solver must be reproduced or independently verified on restart. The previous solver's learned clauses are unavailable. Any fresh full exhaustion would also need to classify the rest of a root after its first key.

Run a longer job only on the named capped synthetic practice inputs. Verify a matched shuffle under the same coordinates and keep the actual puzzle input closed. This proposal has been recorded locally and remains unsubmitted. [Closure inputs](CLOSURE_FORECAST.json) · [Frozen search](FREEZE.json)
"""
    (OUT / "LONG_JOB_PROPOSAL.md").write_text(report)
    return receipt


def close(clean):
    runs = {tag: read(OUT / f"RUN_{tag}.json") for tag in ROOTS
            if (OUT / f"RUN_{tag}.json").is_file()}
    proposal(runs)
    selected = [tag for tag, run in runs.items() if run["status"] == "SAT"]
    prior_fi0 = read(OUT.parent / "fullwidthfive_1641_20261122" / "RESULT.json")
    baseline = prior_fi0["outcomes"]["FI0"]["FI0"]
    assert baseline["status"] == "SAT" and baseline["replay"]["exact_letters"] == 1027
    checkpoint("TRACKED_ROW", date_utc="2026-11-23", step=1655,
               solver="cw1655 v1, stock W5 eager formula and CaDiCaL 3.0.0",
               solver_version="python-sat 1.9.dev17", cards=29, width=5, readers="floor",
               known_letters=1027, read_this_step=selected, roots_tested=list(runs),
               roots_read_with_prior_fi0=["FI0", *selected], practice_total=4,
               budget=dict(plant_awake_seconds=2700, shuffle_awake_seconds=450),
               gate_credit=0)
    retained_paths = {WORK / "outputs" / f"{tag}.json" for tag in selected}
    if retained_paths:
        retained_paths.add(WORK / ".gitignore")
    files = [p for p in WORK.rglob("*") if p.is_file()]
    kept = [pin(p) for p in sorted(retained_paths)]
    deleted = [p for p in files if p not in retained_paths]
    bytes_to_delete = sum(p.stat().st_size for p in deleted)
    checkpoint("RETENTION", status="PLANNED", files_to_remove=len(deleted), bytes_to_remove=bytes_to_delete,
               retained=kept, reason="Replay newly recovered split-practice keys in the next follow-up"
               if kept else "Compact receipts carry all follow-up split and closure data")
    if clean:
        for path in deleted:
            path.unlink()
        for path in sorted((p for p in WORK.rglob("*") if p.is_dir()),
                           key=lambda p: len(p.parts), reverse=True):
            if not any(path.iterdir()):
                path.rmdir()
        if not any(WORK.iterdir()):
            WORK.rmdir()
        checkpoint("RETENTION", status="CLEANED", removed_files=len(deleted), removed_bytes=bytes_to_delete,
                   retained=kept, reason="Replay newly recovered split-practice keys in the next follow-up"
                   if kept else "Compact receipts carry all follow-up split and closure data")
    checkpoint("CLOSEOUT", status="RESEARCH_COMPLETE", **resources())


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--clean", action="store_true")
    args = parser.parse_args()
    close(args.clean)
