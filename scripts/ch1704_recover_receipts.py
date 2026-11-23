"""Finish stage receipts if the parent stalls recomputing a sealed hitting-set bound."""

from functools import lru_cache
import signal
import sys

import ch1704_run as run
from ft1578_runtime import ROOT, awake, read, throw_interrupt, verify, write


def receipt_hit(rows, cores, margins):
    """Find the same optimum by branching on the shortest outstanding core."""
    assert all(core <= set(rows) for core in cores)
    ordered = tuple(sorted(set(cores), key=lambda core: (len(core), sorted(core))))
    if ordered and not ordered[0]:
        return None

    def objective(chosen):
        return len(chosen), sum(margins[x] for x in chosen), sorted(chosen)

    @lru_cache(maxsize=None)
    def visit(remaining):
        if not remaining:
            return frozenset()
        return min((visit(tuple(core for core in remaining if x not in core)) | {x}
                    for x in sorted(remaining[0])), key=objective)

    return visit(ordered)


def recover_stage2():
    assert not (run.OUT / "STAGE2.json").exists()
    freeze_commit = run.published()
    end = read(run.OUT / "STAGE2_START.json")["deadline_awake"]
    prepared = read(run.OUT / "PILOT_INPUTS.json")
    progress = run.taskfile("pilot-progress", "json")
    trials = read(progress) or []
    starts = [*prepared["starts"], dict(prepared["real_first"], label=run.FRESH)]
    assert [x["label"] for x in trials] == [x["label"] for x in starts[:len(trials)]]
    summarized = []
    original_child = run.child
    for row in starts[len(trials):]:
        label = row["label"]
        paths = tuple(ROOT / verify(item)["path"] for item in row["inputs"])
        timing = read(run.taskfile(f"solve-{label}", "timing.json"))
        if timing is not None:
            assert timing["reaped"]
            # Summarize the already sealed worker files without relaunching the worker.
            run.child = lambda *_args, **_kwargs: timing
            try:
                trial = run.search_case(label, paths, end, run.PILOT_SECONDS)
            finally:
                run.child = original_child
            summarized.append(label)
        elif awake() + 2 >= end:
            trial = dict(label=label, status="STAGE_DEADLINE")
        else:
            trial = run.search_case(label, paths, end, run.PILOT_SECONDS)
        trials.append(trial)
        write(progress, trials)
    scored, real = trials[:4], trials[4]
    passed = sum(row["status"] == "CERTIFIED" for row in scored)
    run.stamp("STAGE2_RECEIPT_RECOVERY", status="RECOVERED", freeze_commit=freeze_commit,
              already_reaped=summarized, original_deadline_awake=end,
              changes="The parent computes terminal bounds by branching on an unhit core. The "
              "published worker, objective, per-case budgets, original stage deadline and "
              "acceptance rule are unchanged. Previously run workers are not restarted.")
    preparations = [read(run.taskfile(label, "timing.json")) for label in ("plant", "starts")]
    run.stamp("STAGE2", status="PASS" if passed >= 3 else "FAIL", pilot_certificates=passed,
              trials=scored, real_first=real, replay=prepared["real_first"]["replay"],
              preparations=preparations, decisions_sealed=True)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, throw_interrupt)
    run.minimum_hit = receipt_hit
    actions = {"stage2": recover_stage2, "stage3": run.stage3, "stage4": run.stage4,
               "grade": run.grade, "resources": run.resources}
    actions[sys.argv[1]]()
