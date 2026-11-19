"""Run and grade the frozen repair pilot and its conditional opened panel."""
from collections import deque
from pathlib import Path
import sys

from cl1466_engine import load_case
from sc1409_replay_io import pin, read, verify
from w4c1471_grade import grade_w4
from w4r1482_engine import checked_certificate
from w4r1482_run import (
    BUDGET, CASES, ENGLISH, OLD, inputs, matching, output, puzzle_job, start_stage, supervise_jobs,
)
from w4r1482_watch import GIB, OUT, WORK, checkpoint, remaining, setup


def frozen():
    freeze = read(OUT / "FREEZE.json")
    assert freeze["status"] == "FROZEN_BEFORE_PILOT"
    for item in (*freeze["sources"], freeze["stage1"]):
        verify(item)
    return freeze


def grade(tag, name, arm, rung, spec, timing):
    case = load_case(spec["packet"])
    truth = read(spec["answer"])
    path = output(tag)
    capture = read(path) if path.exists() else {}
    result = grade_w4(case, path, timing, truth)
    legal = result["first_certificate_seconds"]
    raw = capture.get("first_raw_from_launch")
    sidecar = path.with_suffix(".first_raw.json")
    if sidecar.exists():
        raw = read(sidecar)["first_raw_from_launch"]
    window_rows = capture.get("repair_attempts", [])
    records = [row for row in capture.get("certificates", [])
               if row["seconds"] + capture["solver_startup_seconds"] <= timing["budget_seconds"]
               and row["peak_rss_bytes"] < 4 * GIB]
    for record in records:
        key = record["witness"]
        checked_certificate(case, key, key["plaintext"], rung)
    repaired = [row for row in records if row.get("origin") == "window"]
    result.update(
        arm=arm, case=name, rung=rung, first_raw_from_launch=raw,
        first_certificate_from_launch=(None if legal is None else legal+capture["solver_startup_seconds"]),
        first_child_legal_from_launch=capture.get("first_legal_from_launch"),
        repair_attempts=len(window_rows), window_statuses=count_status(window_rows),
        accepted_repairs=len(repaired),
        best_repaired_correct=max((matching(truth["plaintext"], row["witness"]["plaintext"])
                                   for row in repaired), default=None),
    )
    return result


def count_status(rows):
    counts = {}
    for row in rows:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    return counts


def persist(tag, child):
    file = output(tag)
    checkpoint("CAPTURE_" + tag, status="REAPED", child=child, output=pin(file) if file.exists() else None)


def stage2():
    freeze = frozen()
    start_stage(2, reserve=2 * BUDGET + 180)
    checkpoint("PILOT_PIN", status="READY", freeze=pin(OUT / "FREEZE.json"),
               pilot_driver=pin(Path(__file__).resolve().relative_to(Path.cwd())))
    specs = inputs(include_answers=True)
    earlier = read(OUT / "STAGE0.json")
    eligible = earlier["pilot_A_en_truth_scores_higher"]
    settings = {
        "pilot_P_new_en_C1": ("new_en_C1", "P", "C", freeze["seed"], None),
        "pilot_variance_new_en_C1": ("new_en_C1", "control", "C", freeze["variance_seed"], None),
    }
    if eligible:
        settings = {"pilot_PR_A_en": ("A_en", "PR", "A", freeze["seed"],
                                     WORK / "inputs" / "pilot_A_en_start.json"), **settings}
    jobs = [puzzle_job(tag, specs[name], rung, arm, seed=seed, incumbent=incumbent)
            for tag, (name, arm, rung, seed, incumbent) in settings.items()]
    timing = supervise_jobs(jobs, persist)
    grades = {tag: grade(tag, name, arm, rung, specs[name], timing[tag])
              for tag, (name, arm, rung, _, _) in settings.items()}
    a_en = grades.get("pilot_PR_A_en", {})
    p = grades["pilot_P_new_en_C1"]
    repaired_best = a_en.get("best_repaired_correct")
    gain = max(0, (repaired_best or 0) - 909) if eligible else None
    raw_first = p["first_raw_from_launch"]
    passed = (gain is not None and gain >= 30) or raw_first is not None
    checkpoint("STAGE2", status="PASS" if passed else "STOP_LOW_POWER", cases=grades,
               A_en_repair_gain=gain, P_new_en_C1_first_SAT=raw_first,
               P_new_en_C1_first_certificate=p["first_certificate_from_launch"],
               skipped_A_en_score_veto=not eligible)


def archived_controls():
    stage3 = read(OLD / "STAGE3.json")["cases"]
    return {name: {
        "case": name, "arm": "control", "rung": "C", "origin": "1476",
        "certificates": row["certificates"], "first_raw_from_launch": None,
        "first_certificate_from_launch": row["first_from_launch"],
        "best_correct": row["best_correct"], "C1": row["C1"],
        "pass_98": row["pass_98"], "complete_models": row["complete_models"],
        "status": row["status"], "output": verify(row["output"]),
    } for name in ("new_en_C1", "new_en_C2", "new_en_A")
      if (row := stage3.get("control_" + name)) is not None}


def stage3():
    freeze = frozen()
    start_stage(3)
    pilot = read(OUT / "STAGE2.json")
    if pilot["status"] != "PASS":
        checkpoint("STAGE3", status="SKIPPED_PILOT_STOP", cases={})
        return
    specs = inputs(include_answers=True)
    saved = archived_controls()
    veto = set()
    for name, row in read(OUT / "STAGE0.json")["cases"].items():
        wrong = row.get("highest_S5_wrong")
        if wrong and wrong["total"]["S5"]["higher"] == "candidate":
            veto.add(name)
    jobs = [(f"panel_{arm}_{name}", arm, name)
            for arm in ("PR", "P", "control") for name in CASES
            if ((arm == "control" and name not in saved) or (arm != "control" and name not in veto))]
    omitted = [{"case": name, "arms": ["P", "PR"], "reason": "Stage 0 score veto"} for name in sorted(veto)]
    for drop in ("panel_P_C_fi", "panel_P_new_en_A"):
        if (len(jobs) + 1) // 2 * BUDGET + 240 > remaining():
            for job in list(jobs):
                if job[0] == drop:
                    jobs.remove(job)
                    omitted.append(dict(case=job[2], arms=[job[1]], reason="Awake-time forecast"))
    checkpoint("PANEL_PLAN", status="READY", jobs=jobs, omitted=omitted,
               archived_controls=saved, pilot=pin(OUT / "STAGE2.json"))
    captures = {}
    forecast_omissions = []
    queue = deque(jobs)

    def lane():
        while queue:
            tag, arm, name = queue.popleft()
            if remaining() < BUDGET + 200:
                forecast_omissions.append(dict(case=name, arms=[arm], reason="Awake-time launch floor"))
                continue
            child = yield puzzle_job(tag, specs[name], "C", arm, seed=freeze["seed"])
            captures[tag] = child
            persist(tag, child)

    from w4r1482_watch import supervise
    supervise(first=lane(), second=lane())
    reports = {"panel_control_" + name: row for name, row in saved.items()}
    for tag, arm, name in jobs:
        if tag in captures:
            reports[tag] = grade(tag, name, arm, "C", specs[name], captures[tag])
    eligible = [name for name in ENGLISH if f"panel_PR_{name}" in reports]
    paired = [name for name in eligible if f"panel_control_{name}" in reports]
    count = lambda arm, names: sum(reports[f"panel_{arm}_{name}"]["pass_98"] for name in names)
    passes, paired_test, paired_control = count("PR", eligible), count("PR", paired), count("control", paired)
    fi = reports.get("panel_PR_C_fi", {}).get("C1")
    exact = fi is not None and fi["correct"] == 1027
    complete = len(eligible) == len(ENGLISH) and len(paired) == len(ENGLISH) and "panel_PR_C_fi" in reports
    passed = complete and passes >= 3 and exact and paired_test > paired_control
    checkpoint("STAGE3", status="PASS" if passed else "FAIL" if complete else "INCOMPLETE",
               cases=reports, English_PR_passes=passes, evaluated_English=eligible, paired_English=paired,
               paired_PR_passes=paired_test, paired_control_passes=paired_control, Finnish_exact=exact,
               omitted=omitted + forecast_omissions)


if __name__ == "__main__":
    setup()
    {"stage2": stage2, "stage3": stage3}[sys.argv[1]]()
