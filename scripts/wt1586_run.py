"""Run the staged, one-child W4 practice portfolio."""
import fcntl
import subprocess
import sys

from fm1577_common import replay
from ws1584_plants import paths
from ws1584_scale import grade
from wt1586_pins import OPEN_INPUT, OPEN_KEY, PRIOR
from wt1586_runtime import HARD_LIMIT, OUT, ROOT, WORK, awake, checkpoint, pin, read, resources
from wt1586_runtime import run_child, setup, utc, write
from wt1586_worker import VARIANTS

RUNS = WORK / "runs"
WORKER = ROOT / "scripts/wt1586_worker.py"
DEADLINES = {1: 1800, 2: 2400, 3: 4800, 4: HARD_LIMIT}
PILOT = ("seed-a", "renumber", "shuffle", "phase-flip", "mixed", "lazy", "seed-b")
PORTFOLIO = ("seed-a", "lazy", "renumber", "shuffle", "phase-flip", "mixed", "seed-b", "phase-default")
CAPS = {"TIME_CAP", "MEMORY_CAP", "ROUND_CAP"}
NULL_OK = CAPS | {"UNSAT", "UNSAT_ROOT"}
CLOSEOUT_SECONDS = 360


def start_stage(stage, start):
    name = f"STAGE{stage}_START"
    path = OUT / f"{name}.json"
    if not path.exists():
        checkpoint(name, start, status="RUNNING", resources=resources(),
                   stage_cap_seconds=DEADLINES[stage])
    return min(start + HARD_LIMIT - CLOSEOUT_SECONDS,
               start + read(path)["elapsed_awake_seconds"] + DEADLINES[stage])


def capture(run_id, args, cap, deadline):
    path = OUT / f"RUN_{run_id}.json"
    if path.exists():
        return read(path)
    raw_path = RUNS / f"{run_id}.json"
    result = run_child(args(raw_path), raw_path, cap, deadline)
    raw = read(raw_path) if raw_path.exists() else {}
    run = dict(id=run_id, **result, decisions=raw.get("sat", {}).get("decisions"),
               decision_snapshot_seconds=raw.get("elapsed"),
               refinement_rounds=raw.get("refinement_rounds"),
               decision_count_lower_bound=bool(result.get("watchdog")))
    write(path, run)
    return run


def case_paths(cards, language):
    if cards == 29 and language == "EN":
        return OPEN_INPUT, OPEN_KEY, None
    return paths(cards, language)


def case_run(stage, cards, language, variant, cap, deadline, role="plant"):
    plant, known, shuffle = case_paths(cards, language)
    packet = shuffle if role == "shuffle" else plant
    run_id = f"s{stage}-{cards}-{language}-{role}-{variant}"
    known_path = known if role == "assumed" else "-"
    run = capture(run_id,
                  lambda output: [WORKER, variant, packet, output, "{start}", "{cap}", known_path],
                  cap, deadline)
    run.update(cards=cards, language=language, role=role, variant=variant, input=pin(packet))
    snapshot = run.get("output")
    raw = read(ROOT / snapshot["path"]) if snapshot else {}
    if run["status"] == "TIME_CAP" and raw.get("status") == "SAT" and (
            raw["first_model_seconds"] <= run["cap_seconds"]):
        # The timed process can be killed during native teardown after its
        # completed snapshot. The parent verifies that certificate below.
        run["status"] = "SAT"
        run["decision_count_lower_bound"] = False
    if run["status"] == "SAT":
        recovered = raw["certificate"]
        try:
            if role == "shuffle":
                run["shuffle_messages_replayed"] = replay(read(packet), recovered, "W4")
                run["status"] = "SOUNDNESS_ALARM"
            else:
                key = read(known)
                expected = key["certificate"] if cards == 29 else key
                run["grade"] = grade(read(packet), expected, recovered)
                if not run["grade"]["passed"]:
                    run["status"] = "SOUNDNESS_ALARM"
        except (AssertionError, KeyError, TypeError, ValueError) as error:
            run["status"] = "SOUNDNESS_ALARM"
            run["grading_error"] = f"{type(error).__name__}: {error}"
    elif role != "shuffle" and run["status"] in {"UNSAT", "UNSAT_ROOT"}:
        run["status"] = "SOUNDNESS_ALARM"
        run["grading_error"] = "Solver rejected a replay-verified planted key."
    if run["status"] == "ERROR":
        # A replay failure inside the solver precedes publication of a key.
        run["diagnostic"] = "Worker exited with an error; see the pinned local log."
    write(OUT / f"RUN_{run_id}.json", run)
    print(run_id, run["status"], run.get("cpu_seconds"), run.get("decisions"), flush=True)
    return run


def stage1(start):
    deadline = start_stage(1, start)
    toy_run = capture("s1-toys", lambda output: [ROOT / "scripts/wt1586_toys.py", output],
                      150, deadline)
    checks = []
    if toy_run["status"] == "PASS":
        toys = read(ROOT / toy_run["output"]["path"])
        write(OUT / "TOYS.json", toys)
        expected = read(PRIOR / "RUN_W4-29-EN-keyed.json")["initial_cnf"]
        for variant in VARIANTS:
            run = case_run(1, 29, "EN", variant, 150, deadline, "assumed")
            if run["status"] == "SAT" and variant != "lazy" and run["initial_cnf"] != expected:
                run["status"] = "SOUNDNESS_ALARM"
                write(OUT / f"RUN_{run['id']}.json", run)
            checks.append(run)
            if run["status"] != "SAT":
                break
    passed = len(checks) == len(VARIANTS) and all(row["status"] == "SAT" for row in checks)
    checkpoint("STAGE1", start, status="PASS" if passed else "INCOMPLETE",
               toys=toy_run["id"], toy_status=toy_run["status"],
               assumed=[row["id"] for row in checks], required=len(VARIANTS))
    return passed


def freeze_check():
    spec_path = OUT / "PLAN.md"
    relative = spec_path.relative_to(ROOT)
    checked_in = subprocess.check_output(["git", "show", f"HEAD:{relative}"], cwd=ROOT)
    assert checked_in == spec_path.read_bytes(), "PLAN.md needs its freeze commit"
    spec = read(OUT / "PINS.json")
    assert all(pin(ROOT / item["path"]) == item for item in spec["files"]), "Frozen code or input changed"


def stage2(start):
    deadline = start_stage(2, start)
    runs = []
    spread = None
    reason = None
    for variant in PILOT:
        run = case_run(2, 29, "EN", variant, 300, deadline)
        runs.append(run)
        if run["status"] not in CAPS | {"SAT"}:
            reason = run["status"]
            break
    eligible = [row for row in runs if row["status"] in CAPS | {"SAT"}]
    if len(eligible) >= 6 and reason is None:
        fastest = min(eligible, key=lambda row: row["cpu_seconds"])
        slowest = max(eligible, key=lambda row: row["cpu_seconds"])
        ratio = slowest["cpu_seconds"] / fastest["cpu_seconds"]
        spread = dict(fastest=fastest["id"], fastest_cpu_seconds=fastest["cpu_seconds"],
                      slowest=slowest["id"], slowest_cpu_seconds=slowest["cpu_seconds"], ratio=ratio)
        status = "TAILED" if ratio >= 3 else "FLAT" if ratio <= 1.5 else "INTERMEDIATE"
    else:
        status = reason or "INCOMPLETE"
    checkpoint("STAGE2", start, status=status, run_ids=[row["id"] for row in runs], spread=spread)
    return status


def planned_cap(deadline, cap):
    # Leave a second for the watchdog and avoid launching a trivial remainder.
    return min(cap, max(0, int(deadline - awake() - 1)))


def try_plants(stage, n, lang, variants, limit, deadline, null_cap=0):
    rows = []
    plant_deadline = deadline - (null_cap + 3 if null_cap else 0)
    for variant in variants:
        cap = planned_cap(plant_deadline, limit)
        if cap < 60:
            break
        row = case_run(stage, n, lang, variant, cap, plant_deadline)
        rows.append(row)
        if row["status"] not in CAPS:
            break
    return rows


def shuffle_control(stage, cards, winner, cap, deadline):
    return case_run(stage, cards, "EN", winner["variant"], cap, deadline, "shuffle")


def run_ids(rows):
    return [row["id"] for row in rows]


def stage3(start, pilot):
    deadline = start_stage(3, start)
    flat = pilot == "FLAT"
    variants = ("seed-a", "lazy") if flat else PORTFOLIO
    if flat:
        english = []
        for variant in variants:
            row = case_run(3, 33, "EN", variant, 1800, deadline)
            english.append(row)
            if row["status"] not in CAPS | {"SAT"}:
                break
    else:
        english = try_plants(3, 33, "EN", variants, 600, deadline, null_cap=600)
    winner = next((row for row in english if row["status"] == "SAT"), None)
    error = next((row["status"] for row in english if row["status"] not in CAPS | {"SAT"}), None)
    control, finnish = None, []
    if winner and not error:
        control = shuffle_control(3, 33, winner, 600, deadline)
        if control["status"] not in NULL_OK:
            error = control["status"]
        if not error and not flat:
            finnish = try_plants(3, 33, "FI", variants[:4], 600, deadline)
            error = next((row["status"] for row in finnish if row["status"] not in CAPS | {"SAT"}), None)
    cpu = sum(row.get("cpu_seconds", 0) for row in english)
    first_awake, first_stage_awake = None, None
    if winner:
        idx = english.index(winner)
        first_awake = sum(row["elapsed_awake_seconds"] for row in english[:idx]) + winner["first_certificate_seconds"]
        began = start + read(OUT / "STAGE3_START.json")["elapsed_awake_seconds"]
        dispatch_awake = winner["launch_awake"] - began
        first_stage_awake = dispatch_awake + winner["first_certificate_seconds"]
    status = error or ("TAIL-FLAT" if flat else "TAIL-READS-33" if winner else "TAIL-WALL")
    checkpoint("STAGE3", start, status=status, english=run_ids(english), english_cpu_seconds=cpu,
               english_first_certificate_awake_seconds=first_awake,
               english_first_certificate_stage_seconds=first_stage_awake,
               english_first_certificate=winner["id"] if winner else None,
               shuffle=control["id"] if control else None, finnish=run_ids(finnish),
               variants_not_run=list(variants[len(english):]),
               skip_reason="Stage 3 awake limit with matched shuffle reserve" if
               not winner and len(english) < len(variants) and not error else None)
    return status, bool(winner) and not error


def stage4(start):
    deadline = start_stage(4, start)
    rows = try_plants(4, 37, "EN", PORTFOLIO[:4], 900, deadline, null_cap=900)
    winner = next((row for row in rows if row["status"] == "SAT"), None)
    status = next((row["status"] for row in rows if row["status"] not in CAPS | {"SAT"}), None)
    control = None
    if winner and not status:
        control = shuffle_control(4, 37, winner, 900, deadline)
        if control["status"] not in NULL_OK:
            status = control["status"]
    status = status or ("TAIL-READS-37" if winner else "TAIL-READS-33")
    checkpoint("STAGE4", start, status=status, english=run_ids(rows),
               shuffle=control["id"] if control else None, searched=bool(rows),
               available_before_closeout_seconds=max(0, deadline - awake()))
    return status


def main(mode):
    setup()
    start = read(OUT / "START.json")["start_awake"]
    with (WORK / "controller.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if mode == "check":
            return int(not stage1(start))
        if mode != "run":
            raise ValueError(mode)
        assert read(OUT / "STAGE0.json")["status"] == read(OUT / "STAGE1.json")["status"] == "PASS"
        freeze_check()
        pilot = stage2(start)
        if pilot not in {"TAILED", "FLAT", "INTERMEDIATE"}:
            checkpoint("STAGE3", start, status="SKIPPED", reason=f"Pilot {pilot}")
            checkpoint("STAGE4", start, status="SKIPPED", reason="No 33-card certificate")
            return 1
        verdict, go = stage3(start, pilot)
        if go:
            later = stage4(start)
            if later != "TAIL-READS-33":
                verdict = later
        else:
            checkpoint("STAGE4", start, status="SKIPPED", reason="No cleared 33-card English certificate")
        checkpoint("FINISH", start, status=verdict, utc_finish=utc())
        return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
