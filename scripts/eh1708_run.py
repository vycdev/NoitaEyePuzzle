"""Supervise the single-worker row diagnosis and seal its practice decisions."""
from collections import Counter
from importlib.metadata import version
import json
import os
import signal
import subprocess
import sys

from ft1578_runtime import (
    Child, ROOT, awake, environment, free_disk, pin, read, throw_interrupt, utc, verify, write,
)

WORK = ROOT / "generated/exacthit57_1708"
OUT = ROOT / "results/exacthit57_1708_20261123"
START = read(OUT / "START.json")
END = START["start_awake"] + START["hard_awake_seconds"]
CLOSEOUT = 300
environment(WORK / "eh1708_tmp")

from eh1708_inputs import (
    BOOK_CATALOGUE, BOOK_URLS, DEV, GEOMETRY, MAIN, NATIVE, RANKER, SEEDS, STARTS, file, inputs,
)


def checkpoint(name, **values):
    stamp = dict(utc=utc(), awake_seconds=round(awake() - START["start_awake"], 3),
                 remaining_awake_seconds=round(END - awake(), 3), **values)
    write(OUT / f"{name}.json", stamp)
    print(name, stamp.get("status"), stamp["awake_seconds"], flush=True)
    return stamp


def begin(stage, cap=None, from_start=False):
    now = awake()
    deadline = END - CLOSEOUT
    if cap is not None:
        deadline = min(deadline, (START["start_awake"] if from_start else now) + cap)
    if now >= deadline:
        raise TimeoutError(f"Stage {stage} has no time left")
    checkpoint(f"STAGE{stage}_START", status="CLOCK_CHECKED",
               deadline_awake=deadline, free_bytes=free_disk())
    return deadline


def child(label, script, args, deadline, cap, *, bounded=False):
    remaining = min(cap, deadline - awake())
    if remaining <= 0:
        raise TimeoutError(f"No time for {label}")
    log = file(label, "log")
    timing = Child(script, args, log, remaining).wait()
    timing.update(label=label, script=script, log=pin(log))
    write(file(label, "timing.json"), timing)
    print(label, round(timing["awake_seconds"], 2), timing["watchdog"], flush=True)
    assert timing["peak_sampled_threads"] <= 1, timing
    if timing["returncode"] and not (bounded and timing["watchdog"] in {"time", "memory"}):
        raise RuntimeError(f"{label} failed: {log.read_text()[-4000:]}")
    return timing


def prepare(label, action, end, cap, *args):
    dest = file(label, "json")
    timing = child(label, "eh1708_inputs.py", (action, dest, *args), end, cap)
    return read(dest), timing


def stage0():
    end = begin(0, 1800, from_start=True)
    archived = read(file("archive", "json"))
    if archived:
        archive, setup = archived, read(file("archive", "timing.json"))
    else:
        archive, setup = prepare("archive", "archive", end, 300, min(end, awake()+295))
        checkpoint("STAGE0_REGRESSION", status="SEALED", result=archive["regression"])
    trips = read(file("known-key-roundtrips", "json"))
    if trips:
        replay = read(file("known-key-roundtrips", "timing.json"))
    else:
        trips, replay = prepare("known-key-roundtrips", "roundtrips", end, 180)
    profile, time_profile = prepare("old-profile-replay", "profile", end, 300)
    checkpoint("STAGE0", status="PASS", archive=archive, roundtrips=trips, profile=profile,
               timings=[setup, replay, time_profile])


def trial(label, case, settings, deadline, cap, seed=None):
    result_path, journal = file(label, "result.json"), file(label, "cores.jsonl")
    args = lambda start: (*inputs(case), settings, result_path, journal, seed or "-",
                          os.getpid(), min(deadline, start+cap)-1.0)
    time = child(label, "eh1708_solver.py", args, deadline, cap, bounded=True)
    history = (read_event_journal(journal) if journal.exists() else [])
    raw = read(result_path)
    sizes, initial, new, previous = Counter(), [], set(), 0
    for event in history:
        if event["arm"] == "seed":
            initial = event["cores"]
        elif event["arm"] == "A" and "released" in event:
            sizes[f"A:{len(event['released'])}"] += 1
        elif event["arm"] == "B" and "bound" in event:
            sizes[f"B:{event['bound']}"] += 1
        if "core" in event:
            new.add(tuple(event["core"]))
        previous = max(previous, event.get("lower_bound", 0))
    limited = "MEMORY_CAP" if time["watchdog"] == "memory" else "TIME_CAP"
    summary = (dict(raw) if raw and limited != "MEMORY_CAP"
               else dict(status=limited, lower_bound=previous, sizes_tried=dict(sizes),
                         known_cores=len(initial)+len(new)))
    summary.pop("certificate", None)
    summary.update(label=label, case=case, timing=time, seed_cores=len(initial),
                   learned_cores=len(new), journal=pin(journal) if journal.exists() else None,
                   inputs=list(map(pin, inputs(case))), result=pin(result_path) if raw else None,
                   solver_seconds={k: sum(e.get(k, 0) for e in history) for k in
                                   ("selector_seconds", "repair_seconds", "minimization_seconds")},
                   bounded_calls=[e for e in history if e["arm"] == "B"])
    return summary


def read_event_journal(journal):
    with journal.open() as stream:
        return [json.loads(line) for line in stream if line.endswith("\n")]


def stage1_audit():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = begin(1, 3300)
    dest = file("tiny-audit", "json")
    try:
        time = child("tiny-audit-verified", "eh1708_audit.py", (dest,), end, 300)
    except RuntimeError as error:
        checkpoint("STAGE1_AUDIT", status="FAIL", reason=str(error))
        raise
    checkpoint("STAGE1_AUDIT", status="PASS", audit=read(dest), timing=time)


def stage1_final_audit():
    end = read(OUT / "STAGE1_START.json")["deadline_awake"]
    dest = file("final-tiny-audit", "json")
    try:
        time = child("final-tiny-audit", "eh1708_audit.py", (dest,), end, 300)
    except RuntimeError as error:
        checkpoint("STAGE1_AUDIT_FINAL", status="FAIL", reason=str(error))
        raise
    checkpoint("STAGE1_AUDIT_FINAL", status="PASS", audit=read(dest), timing=time)


def stage1_develop():
    assert read(OUT / "STAGE1_AUDIT.json")["status"] == "PASS"
    end = read(OUT / "STAGE1_START.json")["deadline_awake"]
    results = []
    for arm, cap in (("A", 240), ("B", 100)):
        settings = file(f"development-{arm}", "json")
        write(settings, dict(schedule=[[arm, cap]], size_bound=6, repair_seconds=45, build_seconds=65))
        for case in DEV[:3]:
            row = trial(f"dev-{arm}-{case}", case, settings, end, cap)
            results.append(row)
            checkpoint("STAGE1_PROGRESS", status="SEALED", trials=results)
    checkpoint("STAGE1", status="SEALED", trials=results)


def stage1_diverse():
    baseline = read(OUT / "STAGE1.json")
    assert baseline["status"] == "SEALED"
    end = read(OUT / "STAGE1_START.json")["deadline_awake"]
    results = []
    settings = file("development-diverse", "json")
    cap = 390
    write(settings, dict(schedule=[["A", cap]], size_bound=6, repair_seconds=45,
                         build_seconds=65, core_order="diverse"))
    for case in (DEV[1], DEV[2], DEV[0]):
        row = trial(f"dev-diverse-{case}", case, settings, end, cap)
        results.append(row)
        checkpoint("STAGE1_DIVERSE", status="SEALED", trials=results)


def stage1_fixed_transport():
    end = read(OUT / "STAGE1_START.json")["deadline_awake"]
    cap = 150
    settings = file("development-fixed-transport", "json")
    write(settings, dict(schedule=[["B", cap]], size_bound=6, repair_seconds=45,
                         build_seconds=65, core_order="diverse", fixed_transport=True))
    row = trial("dev-fixed-transport-pilot-k6a", DEV[2], settings, end, cap)
    checkpoint("STAGE1_FIXED_TRANSPORT", status="SEALED", trials=[row])


def settings_for(kind, phase):
    # The same 2,400-second schedule is used on both members of the main pair.
    settings = dict(phase["settings"])
    settings["schedule"] = phase["schedules"][kind]
    where = file(f"frozen-{kind}", "json")
    write(where, settings)
    return where


def stage2_freeze(order, split, repair, build, core_order):
    end = begin(2)
    dev = read(OUT / "STAGE1.json")
    assert dev["status"] == "SEALED" and read(OUT / "STAGE1_AUDIT_FINAL.json")["status"] == "PASS"
    assert order in {"AB", "BA"} and 0 < split < 100
    assert core_order in {"smoother", "diverse"}
    fixed_transport = (OUT / "STAGE1_FIXED_TRANSPORT.json").exists()
    budget = {"pilot": 900, "main": 2400, "report83": 1200}
    schedules = {kind: [[order[0], cap * split / 100], [order[1], cap]]
                 for kind, cap in budget.items()}
    frozen_scripts = (
        "eh1708_audit.py", "eh1708_inputs.py", "eh1708_run.py", "eh1708_solver.py",
        "ch1704_native.py", "ch1704_solver.py", "ch1704_inputs.py", "rr1702_solver.py",
        "rr1702_inputs.py", "wt1694_solver.py", "wt1694_rank.cpp", "ck1571_worker.py",
        "ck1571_transport.py", "kn25_1493_eager.py", "kn25_1493_checks.py", "ft1578_runtime.py",
        "sc1409_replay_sat.py", "ds1484_packets.py", "nm1399_run.py", "eg1279_common.py",
        "eg1279_priors.py", "eg1279_generator.py", "tq1283_common.py",
    )
    checkpoint("FREEZE", status="FROZEN", end_checked_awake=end,
               budgets_awake_seconds=dict(**budget, total_pilot=2400, total_run=12600),
               settings=dict(size_bound=6, repair_seconds=repair, build_seconds=build,
                             core_order=core_order, fixed_transport=fixed_transport),
               schedules=schedules, a_selector_call_seconds=2.0, bounded_change_sizes=[3, 4, 5, 6],
               reset_names_fixed=0, fresh_seed_cores="traced fixed-path contradictions only",
               pilot_source=dict(catalogue=BOOK_CATALOGUE, allowed_downloads=BOOK_URLS,
                                 seeds=SEEDS, starts=STARTS, construction="step 1704 rank >= 3"),
               pilot_gate="At least 3 of 4 starts independently certify under 900 seconds each and 2400 aggregate",
               pilot_reserve_seconds_per_later_start=150,
               acceptance="Legal key and independent forward/backward replay of all nine messages",
               main_gate="Fresh power pilot pass, then Finnish and matched suffix shuffle and English",
               report83_gate="Finnish certified, shuffle proof of no key at size 6, and at least 2400 seconds left",
               fixed_formulation="Step 1704 narrowed row repair and 1702 compact whole-text formula",
               main_inputs={name: list(map(pin, inputs(name))) for name in MAIN},
               frozen_dependencies=[*(pin(ROOT / "scripts" / name) for name in frozen_scripts),
                                    pin(GEOMETRY), pin(NATIVE), pin(RANKER)],
               audit=pin(OUT / "STAGE1_AUDIT_FINAL.json"), development=pin(OUT / "STAGE1.json"),
               diverse_development=pin(OUT / "STAGE1_DIVERSE.json") if (OUT / "STAGE1_DIVERSE.json").is_file() else None,
               fixed_transport_development=pin(OUT / "STAGE1_FIXED_TRANSPORT.json") if fixed_transport else None,
               environment=dict(python=sys.version.split()[0],
                                packages={x: version(x) for x in ("numpy", "scipy", "python-sat")}),
               closeout_reserve_seconds=CLOSEOUT, worker_threads=1, rss_cap_bytes=5*(1 << 30))


def published(commit):
    path = OUT / "FREEZE.json"
    frozen = read(path)
    assert frozen["status"] == "FROZEN"
    pinned = subprocess.check_output(
        ["git", "show", f"{commit}:{path.relative_to(ROOT)}"], cwd=ROOT
    )
    assert path.read_bytes() == pinned
    subprocess.run(["git", "merge-base", "--is-ancestor", commit, "origin/main"], cwd=ROOT, check=True)
    for spec in frozen["frozen_dependencies"]:
        verify(spec)
    commit = subprocess.check_output(["git", "rev-parse", commit], text=True, cwd=ROOT).strip()
    checkpoint("STAGE2", status="PUBLISHED", freeze=pin(path), commit=commit)
    return frozen


def after_seal_grade(stage):
    decisions = OUT / f"STAGE{stage}.json"
    graded, timing = prepare(f"grade-{stage}", "grade", END - 120, 90, decisions)
    checkpoint(f"STAGE{stage}_GRADE", status="PASS", cases=graded, timing=timing)


def stage3(commit):
    frozen = published(commit)
    end = begin(3, frozen["budgets_awake_seconds"]["total_pilot"])
    try:
        prep, timing = prepare("fresh-inputs", "fresh", end, 240)
    except (RuntimeError, TimeoutError) as error:
        checkpoint("PILOT_INPUTS", status="BLOCKED", reason=str(error))
        checkpoint("STAGE3", status="BLOCKED", gate="FAIL", passes=0, trial_count=0,
                   trials=[], reason=str(error))
        return
    checkpoint("PILOT_INPUTS", status="SEALED", preparation=prep, timing=timing)
    settings = settings_for("pilot", frozen)
    results = []
    for i, (case, _, _) in enumerate(STARTS):
        reserve = (len(STARTS)-1-i) * frozen["pilot_reserve_seconds_per_later_start"]
        case_end = end-reserve
        if awake() >= case_end:
            row = dict(label=case, case=case, status="STAGE_CAP_BEFORE_LAUNCH")
        else:
            row = trial(case, case, settings, case_end, frozen["budgets_awake_seconds"]["pilot"])
        results.append(row)
        checkpoint("STAGE3_PROGRESS", status="SEALED", trials=results)
    passes = sum(row["status"] == "CERTIFIED" for row in results)
    checkpoint("STAGE3", status="SEALED", gate="PASS" if passes >= 3 else "FAIL", passes=passes,
               trial_count=4, trials=results, settings=pin(settings))
    after_seal_grade(3)


def stage4():
    lead = read(OUT / "STAGE3.json")
    if lead["gate"] != "PASS":
        checkpoint("STAGE4", status="GATED_OFF", reason="Pilot certified fewer than three starts")
        return
    end = begin(4)
    frozen = read(OUT / "FREEZE.json")
    assert all(verify(p) for pins in frozen["main_inputs"].values() for p in pins)
    settings = settings_for("main", frozen)
    results = []
    cap = frozen["budgets_awake_seconds"]["main"]
    for case in MAIN:
        if awake() >= end:
            row = dict(label=case, case=case, status="GLOBAL_CAP_BEFORE_LAUNCH")
        else:
            row = trial(case, case, settings, end, cap)
        results.append(row)
        checkpoint("STAGE4_PROGRESS", status="SEALED", trials=results)
    pair = [r["status"] for r in results[:2]]
    outcomes = {"CERTIFIED": "KEY", "TIME_CAP": "UNRESOLVED",
                "PROVED_ABOVE_BOUND": "NO_KEY_THROUGH_SIX", "HARD_UNSAT": "NO_LEGAL_KEY"}
    shuffle = outcomes.get(pair[1], "UNRESOLVED")
    checkpoint("STAGE4", status="SEALED", trials=results, settings=pin(settings),
               shuffle=shuffle, passes=(pair[0] == "CERTIFIED" and shuffle.startswith("NO_")))
    after_seal_grade(4)


def stage5():
    lead = read(OUT / "STAGE4.json")
    if not lead.get("passes"):
        checkpoint("STAGE5", status="GATED_OFF", reason="No certified main Finnish result with a resolved silent shuffle")
        return
    if END - awake() < 2400:
        checkpoint("STAGE5", status="GATED_OFF", reason="Less than 40 minutes of measured awake time remain")
        return
    end = begin(5)
    _, timing = prepare("first83", "first83", end, 180)
    frozen = read(OUT / "FREEZE.json")
    settings = settings_for("report83", frozen)
    cap = frozen["budgets_awake_seconds"]["report83"]
    result = trial("report83", "83-fi-full", settings, end, cap)
    result.pop("certificate_branch", None)
    result.pop("certificate_seconds", None)
    checkpoint("STAGE5", status="SEALED", trials=[result], first_choice=timing, settings=pin(settings))
    after_seal_grade(5)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, throw_interrupt)
    command, *args = sys.argv[1:]
    if command == "2freeze":
        stage2_freeze(args[0], *map(int, args[1:4]), args[4])
    else:
        stages = {"0": stage0, "1audit": stage1_audit, "1dev": stage1_develop,
                  "1diverse": stage1_diverse, "1fixed": stage1_fixed_transport,
                  "1audit-final": stage1_final_audit, "3": stage3, "4": stage4, "5": stage5}
        stages[command](*args)
