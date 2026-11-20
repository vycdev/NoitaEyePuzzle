"""Measure unbranched certificate latency for an opened Noita puzzle panel."""
from pathlib import Path
import signal
import subprocess
import sys
import time

from cl1466_engine import load_case
from ds1484_packets import replay
from lr1434_score import Model, select
from sc1409_replay_io import pin, read, text_hash, verify, write
from sc1527_prepare import ENGINE, PLAN
from sc1527_runtime import Child, Job, OUT, PYTHON, WORK, awake, batch, checkpoint, origin, setup

LETTERS = "abcdefghijklmnopqrstuvwxyz "


def verify_plan():
    plan = read(PLAN)
    for entry in plan["cases"].values():
        for row in entry.values():
            if row:
                verify(row)
    for row in (plan["source_pins"] + plan["generators"] + plan["c1"]["code_and_guard"]
                + plan["c1"]["score_assets"] + [plan["c1"]["threshold_manifest"]]):
        verify(row)
    return plan


def budget(plan, name):
    return plan["budgets_by_cards"][name.split("_")[0]]


def result_path(work, name):
    return work / "outputs" / f"{name}.json"


def run_job(name, entry, cap, limit, work=WORK):
    return Job(name, cap, lambda start: [PYTHON, "-B", ENGINE, entry["clause"]["path"], entry["root"]["path"],
                                         result_path(work, name), start + cap - .8, limit, start, "E+P"])


def candidates(result, cap, mem):
    startup = result.get("solver_startup_seconds", 0)
    return [row for row in result.get("certificates", []) if
            row["seconds"] + startup <= cap and row["peak_rss_bytes"] < mem]


def assess(entry, records, plan, include_text=True):
    case = load_case(entry["clause"]["path"])
    packet = case.packet()
    truth = replay(packet, read(entry["answer"]["path"])) if entry["answer"] else None
    texts = [replay(packet, row["witness"]) for row in records]
    assert len(set(texts)) == len(texts) <= plan["text_limit"]
    assert all(row["text_sha256"] == text_hash(row["witness"]["plaintext"]) for row in records)
    indices, scores = select(Model(case), records, plan["c1"]["thresholds"]) if records else ({"C1": None}, [])
    differences = [None if truth is None else [i for i, (x, y) in enumerate(zip(truth, text, strict=True))
                                               if x != y] for text in texts]
    accuracies = [None if positions is None else len(truth) - len(positions) for positions in differences]

    def details(i, show):
        if i is None:
            return None
        row = dict(scores[i], correct=accuracies[i], exact_messages=9,
                   residual_positions=differences[i], equivalent=truth is not None)
        if show:
            row["text"] = ["".join(LETTERS[x] for x in line) for line in records[i]["witness"]["plaintext"]]
        return row

    best_score = max(range(len(scores)), key=lambda i: scores[i]["S"], default=None)
    best = max(range(len(scores)), key=lambda i: (accuracies[i], scores[i]["S"]), default=None) if truth else best_score
    chosen = indices["C1"]
    return dict(certificates=len(records), C1=details(chosen, False), best=details(best, include_text),
                best_language_score=details(best_score, False),
                readable=sum(row["old4"] >= plan["readable_old4"] for row in scores))


def grade(name, timing, plan):
    entry = plan["cases"][name]
    path = result_path(WORK, name)
    result = read(path) if path.is_file() else {}
    assert result.get("arm", "E+P") == "E+P"
    recs = candidates(result, timing["budget_seconds"], plan["watchdog_bytes"])
    evaluable = bool(result and not result.get("replay_rejections")
                     and timing["watchdog"] in (None, "time")
                     and (timing["returncode"] == 0 or timing["watchdog"] == "time"))
    info = assess(entry, recs, plan)
    status = result.get("status", "BEFORE_SNAPSHOT")
    startup = result.get("solver_startup_seconds", 0)
    first = recs[0]["seconds"] + startup if recs else None
    return dict(info, status=status, evaluable=evaluable, first_certificate_seconds=first,
                first_model_seconds=result.get("first_model_seconds"), partial_models=0,
                complete_sat_models=result.get("complete_sat_models"), replay_rejections=result.get("replay_rejections"),
                build_and_root_seconds=result.get("build_and_root_seconds"),
                sat=result.get("sat"), timing=timing, output=pin(path) if path.is_file() else None)


def record_stage(stage, timings, skipped, plan):
    sealed = {name: pin(result_path(WORK, name)) if result_path(WORK, name).exists() else None for name in timings}
    checkpoint(f"STAGE{stage}_SEAL", status="SEALED", outputs=sealed)
    grades = {name: grade(name, timing, plan) for name, timing in timings.items()}
    assert all(sealed[name] == row["output"] for name, row in grades.items())
    checkpoint(f"STAGE{stage}", status="COMPLETE" if not skipped else "PARTIAL",
               success=any(row["certificates"] for row in grades.values()) if stage == 1 else None,
               runs=grades, skipped=skipped,
               partial_model_note="The eager engine yields full formula assignments only. Search slices returning unknown do not yield models.")


def stage1(plan):
    checkpoint("STAGE1_START", status="RUNNING", freeze=pin(PLAN), budget=2400)
    jobs = [run_job(name, plan["cases"][name], budget(plan, name), plan["text_limit"]) for name in plan["stages"]["1"]]
    timing = batch(jobs, origin() + 14400 - 900)
    record_stage(1, timing, {}, plan)


def stage2(plan):
    deadline = origin() + 14400 - plan["stage2_closeout_reserve"]
    lanes = [list(x) for x in plan["stages"]["2"]]
    skipped, timing, active = {}, {}, {}
    drop_order = ["31_null", "29_fi1", "29_fi0", "29_en1", "29_en0"]
    while any(name in lane for lane in lanes for name in drop_order) and max(
            sum(budget(plan, name) + 1 for name in lane) for lane in lanes) + 30 > deadline - awake():
        name = next(name for name in drop_order if any(name in lane for lane in lanes))
        lane = next(lane for lane in lanes if name in lane)
        lane.remove(name)
        skipped[name] = "Conservative full-cap schedule exceeds the remaining awake budget."
    checkpoint("STAGE2_START", status="RUNNING", lanes=lanes, prelaunch_skips=skipped,
               search_seconds_left=deadline-awake())
    try:
        while active or any(lanes):
            for i, lane in enumerate(lanes):
                if i not in active and lane:
                    name = lane.pop(0)
                    seconds = budget(plan, name)
                    if awake() + seconds > deadline:
                        skipped[name] = "Insufficient awake time for the frozen cap."
                        continue
                    job = run_job(name, plan["cases"][name], seconds, plan["text_limit"])
                    try:
                        active[i] = Child(job, WORK, deadline)
                    except RuntimeError as exc:
                        skipped[name] = str(exc)
                        continue
                    print("Worker started", name, flush=True)
            for i, child in list(active.items()):
                record = child.poll()
                if record:
                    name = child.job.name
                    timing[name] = record
                    del active[i]
                    report = read(result_path(WORK, name)) if result_path(WORK, name).exists() else {}
                    print("Worker reaped", name, record["watchdog"], report.get("status"),
                          len(report.get("certificates", [])), flush=True)
            if active:
                time.sleep(.25)
    finally:
        for child in active.values():
            child.poll("interrupted")
    record_stage(2, timing, skipped, plan)


def interrupts(signum, frame):
    raise KeyboardInterrupt(f"Interrupted with signal {signum}")


if __name__ == "__main__":
    setup()
    for signum in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(signum, interrupts)
    frozen_commit, = sys.argv[1:]
    raw = subprocess.check_output(["git", "show", f"{frozen_commit}:{PLAN}"], timeout=25)
    assert raw == PLAN.read_bytes()
    subprocess.run(["git", "merge-base", "--is-ancestor", frozen_commit, "origin/main"], check=True, timeout=25)
    data = verify_plan()
    checkpoint("TIMED_START", status="FROZEN_ON_ORIGIN", freeze_commit=frozen_commit, freeze=pin(PLAN))
    for index, run in ((1, stage1), (2, stage2)):
        if not (OUT / f"STAGE{index}.json").exists():
            run(data)
