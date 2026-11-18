"""Run the frozen SUBTREE716 pilot and bounded synthetic development decode."""
import math
import shutil
import time

from st1402_check import PAST, audit, collect, kill_and_reap, launch
from st1402_run import (
    FRESH, HIST, RESULTS, ROOT, checkpoint, input_pair, pin, puzzle, read,
    verify_pin,
)

CASES = (
    ("1398", "en0"), ("1398", "fi0"), ("1398", "en1"), ("1398", "null_en0"),
    ("1398", "fi1"), ("1393", "en0"), ("1393", "fi1"),
)
PILOT_SECONDS = 600
CASE_SECONDS = 3600
STAGE_SECONDS = 5400
COMPLETION_RESERVE = 80


def case_input(step, case):
    source, answer = input_pair(FRESH if step == "1398" else PAST, case)
    return source, read(answer) if answer else None


def baseline(step, case):
    trace = RESULTS / f"TRACE_{step}_{case}.json"
    reference = RESULTS / f"BASELINE_{step}_{case}.json"
    if case.startswith("null"):
        return dict(planted_depth=None, basis="Shuffled null has no planted key")
    if trace.exists():
        item = read(trace)
        return dict(planted_depth=item["deepest_planted_depth"], basis=str(trace.relative_to(ROOT)))
    if reference.exists():
        item = read(reference)
        return dict(planted_depth=item["depth"], basis=item["basis"], bound=item.get("bound"))
    if step == "1393":
        item = read(HIST / f"TRACE_{case}.json")
        return dict(planted_depth=item["max_full_depth"], basis="Archived 600-second trace only")
    return dict(planted_depth=None, basis="Archived fast run did not record planted compatibility")


def job_for(prefix, step, case, cap):
    assert shutil.disk_usage(ROOT).free >= 6 * 1024 ** 3
    source, truth = case_input(step, case)
    return launch(f"{prefix}_{step}_{case}", source, cap, truth)


def grade(job, step, case):
    report = audit(job["tag"], job["source"], job["truth"])
    depth = report["sweep"]["deepest_planted"] if job["truth"] is not None else None
    report.update(step=step, case=case, native_cap_seconds=job["cap"], child_pid=job["child"].pid,
                  input=pin(job["path"]), deepest_planted_depth=depth,
                  frozen=baseline(step, case), returncode=job["child"].returncode)
    checkpoint(f"RUN_{job['tag']}", **report)
    return report


def pilot(deadline):
    references = read(RESULTS / "STAGE1.json")["traces"]
    jobs = []
    try:
        for step, case in CASES[:2]:
            jobs.append(job_for("pilot", step, case, PILOT_SECONDS))
        collect(jobs, deadline)
    finally:
        for job in jobs:
            kill_and_reap(job)
    rows = {}
    for job, (step, case) in zip(jobs, CASES[:2], strict=True):
        result = grade(job, step, case)
        frozen = references[case]["frozen_600_upper_bound"]
        rows[case] = dict(**result, conservative_pilot_gain=result["deepest_planted_depth"] - frozen,
                          frozen_600_upper_bound=frozen)
    passed = any(row["conservative_pilot_gain"] > 0 for row in rows.values())
    checkpoint("PILOT", status="PASS" if passed else "FAIL_POWER", results=rows,
               criterion="At least one planted depth exceeds the full-run frozen depth. The archival log has no timestamps, so this bounds the 600 s frozen depth from above.")
    return passed


def decode(deadline):
    # Keep the two pilot plants, the previously solved English case and the
    # null ahead of optional calls. Drop low-priority cases in the requested
    # order when there is no room for their entire native budget.
    scheduled = list(CASES)
    pending = {}
    results = {}
    dropped = []
    try:
        while scheduled or pending:
            for key, job in list(pending.items()):
                child = job["child"]
                if child.poll() is not None:
                    assert child.returncode == 0, (job["tag"], child.returncode)
                    del pending[key]
                    results[key] = grade(job, *key)
            while len(pending) < 2 and scheduled:
                key = scheduled.pop(0)
                available = math.floor(deadline - puzzle.awake() - 15)
                if available < CASE_SECONDS and key in CASES[4:]:
                    dropped.append(dict(step=key[0], case=key[1], remaining_native_seconds=max(0, available)))
                    continue
                if available <= 0:
                    dropped.append(dict(step=key[0], case=key[1], remaining_native_seconds=0))
                    continue
                pending[key] = job_for("decode", *key, min(CASE_SECONDS, available))
                checkpoint(f"LAUNCH_{pending[key]['tag']}", step=key[0], case=key[1],
                           native_cap_seconds=pending[key]["cap"], pid=pending[key]["child"].pid)
            if not pending:
                continue
            remaining = min(deadline, *(job["started"] + job["cap"] + 15 for job in pending.values())) - puzzle.awake()
            if remaining <= 0:
                raise TimeoutError([job["tag"] for job in pending.values()])
            time.sleep(min(2, remaining))
    finally:
        for job in pending.values():
            kill_and_reap(job)
    return results, dropped


def stage3():
    freeze = read(RESULTS / "STAGE2.json")
    assert freeze["status"] == "PASS"
    for row in freeze["build"]:
        verify_pin(row)
    began = puzzle.awake()
    hard = read(RESULTS / "START.json")["start_awake"] + 12600
    deadline = min(began + STAGE_SECONDS, hard) - COMPLETION_RESERVE
    checkpoint("STAGE3_START", stage_limit_seconds=STAGE_SECONDS, budget_per_case=CASE_SECONDS,
               pilot_seconds=PILOT_SECONDS, compute_deadline_awake=deadline, freeze=pin(RESULTS / "STAGE2.json"))
    if not pilot(deadline):
        checkpoint("STAGE3", status="FAIL_POWER", results={}, dropped=[], handoff=False)
        return
    rows, dropped = decode(deadline)
    successes = [case for (step, case), row in rows.items()
                 if step == "1398" and case in ("en0", "fi0", "fi1")
                 and (row["best_correct"] or 0) >= 1007]
    controls = {}
    for step, case in (("1398", "en1"), ("1393", "fi1")):
        result = rows.get((step, case))
        if result is None:
            result = read(RESULTS / f"CHECK_check_{step}_{case}.json")
            controls[f"{step}_{case}"] = dict(source="Stage 2 fallback", certificates=result["certificates"])
        else:
            controls[f"{step}_{case}"] = dict(source="Stage 3", certificates=result["certificates"])
    null = rows.get(("1398", "null_en0"))
    null_full = null is not None and (null["native_cap_seconds"] == CASE_SECONDS or
                                     null["status"] in ("ALL", "UNSAT", "BEAM_EXHAUSTED"))
    passed = (len(successes) >= 2 and all(row["certificates"] > 0 for row in controls.values())
              and null_full and null["certificates"] == 0)
    checkpoint("STAGE3", status="PASS" if passed else "NO_PASS", successes=successes,
               controls=controls, results={f"{step}_{case}": value for (step, case), value in rows.items()},
               null_full_budget_or_exhausted=null_full, dropped=dropped, handoff=bool(passed))


if __name__ == "__main__":
    try:
        stage3()
    except Exception as exc:
        checkpoint("STAGE3_ERROR", status="INCOMPLETE", error=repr(exc))
        raise
