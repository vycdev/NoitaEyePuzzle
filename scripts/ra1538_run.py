"""Run and checkpoint the ROWAGREE29 synthetic development stages."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

import bg1535_run as controller
from ra1538_inputs import BG, EN0, OUT, ROOT, SOLVER, WORK, archive_pools, prepare
from sc1409_replay_io import pin, read, write

PLAN_COMMIT = "c73aa4bf4"
PLAN = OUT / "PLAN.md"
ADAPTER = ROOT / "scripts/ra1538_pins.py"


def configure():
    controller.ROOT, controller.WORK, controller.OUT, controller.SOLVER = ROOT, WORK, OUT, SOLVER
    controller.configure()


def verify_plan():
    path = PLAN.relative_to(ROOT)
    archived = subprocess.check_output(["git", "show", f"{PLAN_COMMIT}:{path}"], cwd=ROOT)
    assert archived == PLAN.read_bytes()
    subprocess.run(["git", "merge-base", "--is-ancestor", PLAN_COMMIT, "origin/main"], cwd=ROOT, check=True)
    return dict(commit=PLAN_COMMIT, sha256=sha256(archived).hexdigest())


def start_stage(name, limit):
    now = controller.awake()
    hard = read(OUT / "START.json")["awake_clock"] + 12600
    deadline = min(now + limit, hard - 240)
    if name == "STAGE0":
        deadline = min(deadline, read(OUT / "START.json")["awake_clock"] + limit)
    assert now < deadline, (name, "awake time exhausted")
    controller.checkpoint(f"{name}_START", status="RUNNING", awake_deadline=deadline,
                          stage_cap_seconds=limit, awake_available_seconds=round(deadline - now, 3))
    return deadline


def stage0():
    deadline = start_stage("STAGE0", 1500)
    plan = verify_plan()
    cases, inputs = prepare()
    controller.checkpoint("INPUTS", status="HASHES_VERIFIED", plan=plan, **inputs)
    archives = archive_pools(cases)
    controller.checkpoint("ARCHIVED_REPLAY", status="REPLAYED", **archives)

    case = cases[EN0]
    alt = read(BG / "STAGE0_CHECKS.json")["checks"]["391-en0"]["result"]["wrong_row"]
    alt_path = WORK / "archive" / "legal_alternate.json"
    write(alt_path, alt)
    plant_args = [case[k]["path"] for k in ("packet", "root", "answer")] + [alt_path]
    controls = {}
    for label, args, nominal in (("toy", [], 120), ("plant", plant_args, 450)):
        output = WORK / "outputs" / f"check_{label}.json"
        cap = min(nominal, deadline - controller.awake() - 5)
        assert cap > 0, (label, "Stage 0 cap")
        timing = controller.run_child(f"check_{label}", cap,
                                      lambda _: [controller.PYTHON, "-B", ADAPTER, label, *args, output])
        assert timing["reaped"] and timing["returncode"] == 0 and timing["watchdog"] is None, timing
        record = read(output)
        assert record["status"] == "PASS"
        controls[label] = dict(result=record, output=pin(output), timing=timing)
    assert controls["plant"]["result"]["cnf"] == case["original_cnf"]
    assert controller.awake() < deadline
    controller.checkpoint("STAGE0", status="PASS", controls=controls, agreement_graded=False,
                          archived_replay=pin(OUT / "ARCHIVED_REPLAY.json"),
                          verified_inputs=pin(OUT / "INPUTS.json"))


def stage1():
    from ra1538_agreement import calibrate

    deadline = start_stage("STAGE1", 1800)
    if calibrate(controller, deadline, verify_plan()):
        return
    controller.checkpoint("STAGE2", status="POWER_GATE_CLOSED", arms_run=0,
                          reason="391 EN0 failed the frozen Stage 1 power gate",
                          reading_verdict="CLOSED_AT_CALIBRATION")
    controller.checkpoint("STAGE3", status="NOT_TRIGGERED", arms_run=0,
                          reason="Stage 2 did not run")


def search():
    from ra1538_search import stage2, stage3, verdict

    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    verify_plan()
    stage2(controller, start_stage("STAGE2", 5700))
    second = read(OUT / "STAGE2.json")
    hard = read(OUT / "START.json")["awake_clock"] + 12600
    if not second["stage3_trigger"]:
        controller.checkpoint("STAGE3", status="NOT_TRIGGERED", reason="Neither miss reached 900 correct")
    elif hard - controller.awake() < 300:
        controller.checkpoint("STAGE3", status="DROPPED_FOR_TIME",
                              reason="Reserved the remaining time for required arms and closeout")
    else:
        stage3(controller, start_stage("STAGE3", 1230))
    verdict(controller)


def refresh_verdict():
    from ra1538_search import stage3, verdict

    second = read(OUT / "STAGE2.json")
    third = read(OUT / "STAGE3.json")
    hard = read(OUT / "START.json")["awake_clock"] + 12600
    if third["status"] == "DROPPED_FOR_TIME" and second["stage3_trigger"] and hard - controller.awake() >= 300:
        write(OUT / "STAGE3_SCHEDULE.json", third)
        stage3(controller, start_stage("STAGE3", 1230))
    verdict(controller)


if __name__ == "__main__":
    configure()
    {"stage0": stage0, "stage1": stage1, "search": search, "verdict": refresh_verdict}[sys.argv[1]]()
