"""Run the opened 840-letter puzzle control, then the conditional sealed panel."""
import os
import sys

from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write
import l57_1729_panel as panel
import l57_1729_run as run
from l57_1729_packets import SOURCE_RECEIPTS, cuts_for

RUNG = 840
OPEN_ORDER = ("fi0", "fi-shuffle")
GENERATION_CAP = 360
SEALED_GENERATION_CAP = 600


def elapsed_cpu():
    records = [read(path) for path in sorted(run.TMP.glob("*.timing.json"))]
    assert all(row["reaped"] for row in records)
    return dict(workers_reaped=len(records), worker_cpu_seconds=round(sum(row["cpu_seconds"] for row in records), 3),
                peak_rss_bytes=max((row["peak_rss_bytes"] for row in records), default=0),
                max_sampled_threads=max((row["peak_sampled_threads"] for row in records), default=0))


def seals(mode):
    return (run.WORK / f"{mode}-{RUNG}-evaluator", run.WORK / f"{mode}-{RUNG}-corpora/sources")


def check_locked(mode):
    assert all(path.stat().st_mode & 0o777 == 0 for path in seals(mode))


def set_locked(mode, locked):
    for path in seals(mode):
        path.chmod(0 if locked else 0o700)


def guard(mode):
    check_locked(mode)
    os.environ["L57_1729_CLOSED_ANSWERS"] = os.pathsep.join(map(str, seals(mode)))


def draw(mode, order, cap, end):
    path = run.WORK / f"{mode}-{RUNG}-intake.json"
    timing = None
    if not path.exists():
        timing = run.launch("l57_1729_worker.py", ("generate", mode, RUNG, path),
                            f"{mode}-{RUNG}-generate", cap, end)
        if timing["returncode"] or timing["watchdog"]:
            raise RuntimeError((timing, (ROOT / timing["log"]["path"]).read_text()))
    check_locked(mode)
    intake = read(path)
    assert set(intake["inputs"]) == {panel.goal(label, mode) for label in order}
    assert len(intake["commitments"]) == len(order) - sum(label.endswith("-shuffle") for label in order)
    assert intake["fresh_text_checked"] and intake["distinct_editions"]
    return intake, timing


def opened():
    if panel.out("STAGE1").is_file():
        return
    precheck = read(panel.out("STAGE0"))
    assert precheck["status"] == "PASS"
    end = min(run.begin(1, run.HARD), run.hard_end() - run.RESERVE)
    caps = run.bind()
    assert caps == precheck["caps"]
    intake, generation = draw("opened", OPEN_ORDER, GENERATION_CAP, end)
    pairs = {tag: run.pair_of(row) for tag, row in intake["inputs"].items()}
    guard("opened")
    cases = {}
    for label in OPEN_ORDER:
        free_disk()
        required = panel.single_case_limit(label, caps)
        if end - awake() < required:
            raise TimeoutError(f"Opened {label}: {required} seconds needed before reserve")
        progress = run.output(f"opened-{label}-receipt")
        if not progress.is_file():
            run.checkpoint("OPENED_" + label.upper().replace("-", "_") + "_START", status="RUNNING",
                           bound_awake_seconds=required)
            began = awake()
            case = panel.decide(label, "opened", RUNG, pairs, cases, caps, end)
            write(progress, dict(case=case, case_awake_seconds=round(awake()-began, 3)))
        cases[label] = read(progress)["case"]
    os.environ.pop("L57_1729_CLOSED_ANSWERS", None)
    set_locked("opened", False)
    stats = panel.assess(intake, cases, "opened", RUNG)
    passed = stats["qualifying"] == 1 and stats["shuffle_keys"] == 0
    run.checkpoint("STAGE1", status="PASS" if passed else "MISS", scope="OPENED_REPORT_ONLY",
                   generation=panel.timing(generation) if generation else None,
                   intake=pin(run.WORK / f"opened-{RUNG}-intake.json"),
                   cases={label: dict(decision=cases[label]["local_decision"],
                                     receipt=pin(run.output(f"opened-{label}-receipt")),
                                     case_awake_seconds=read(run.output(f"opened-{label}-receipt"))["case_awake_seconds"])
                          for label in OPEN_ORDER},
                   **stats, **elapsed_cpu())


def checkpoint_once(label, **values):
    return read(panel.out(label)) or run.checkpoint(label, **values)


def task_scripts():
    names = ("run", "exec", "worker", "packets", "panel", "ladder", "coverage", "close")
    return [ROOT / f"scripts/l57_1729_{name}.py" for name in names]


def preregister():
    assert read(panel.out("STAGE1"))["status"] == "PASS"
    before = read(panel.out("STAGE0"))
    assert before["status"] == "PASS" and before["historical_shuffle"] != "LEGAL_KEY"
    caps = run.bind()
    assert before["caps"] == caps
    path = panel.out("PREREGISTRATION")
    if not path.exists():
        prior = [run.PRIOR / panel.decision_path(label).name for label in panel.ORDER]
        prev_seconds = {label: read(p)["case_awake_seconds"]
                        for label, p in zip(panel.ORDER, prior, strict=True)}
        current_seconds = read(panel.out("STAGE1"))["cases"]["fi0"]["case_awake_seconds"]
        forecast = {
            "en": max(prev_seconds["en0"], prev_seconds["en1"]),
            "fi": max(prev_seconds["fi0"], prev_seconds["fi1"], current_seconds),
        }
        forecast["panel"] = round(1.10 * (2 * sum(forecast.values()) + 2 * caps["shuffle"]), 3)
        rule = read(run.V3 / "PREREGISTRATION.json")["pass_rule"] | dict(
            scope="Synthetic 57-card L1249 practice with 840 supplied letters")
        run.checkpoint("PREREGISTRATION", status="FROZEN_BEFORE_PACKET_GENERATION",
                       model="57-card L1249", supplied=RUNG, hidden=1027-RUNG, cuts=cuts_for(RUNG),
                       alphabet=27, framing="Nine independently reset messages with floor-spaced readers",
                       pipeline="frozen v3", freeze_revision=run.FREEZE_REV,
                       freeze=pin(run.V3 / "FREEZE_V3.json"), frozen_code=before["code"],
                       baseline=pin(run.BASE / "FREEZE.json"),
                       code=[pin(p) for p in task_scripts()
                             if p.stem.rsplit("_", 1)[-1] not in {"coverage", "close"}],
                       memory_library=before["memory_library"], memory_source=before["memory_source"],
                       opened_pair=pin(panel.out("STAGE1")), caps=caps, starts=16,
                       name_awake_seconds=180, handoff_awake_seconds=60,
                       case_order=panel.ORDER,
                       case_launch_bounds={label: panel.single_case_limit(label, caps) for label in panel.ORDER},
                       generation_cap=SEALED_GENERATION_CAP, forecast=forecast,
                       forecast_sources=[pin(p) for p in prior],
                       reserve_awake_seconds=run.RESERVE, pass_rule=rule,
                       generation="1712 generator and protected matched shuffle. Select the largest eligible "
                                  "pinned local body for each label from the fixed source receipts without "
                                  "repeating editions or the opened Finnish edition. One fresh 63-bit seed "
                                  "per plant. Check full texts and passage offsets against available prior draws.",
                       source_receipts=[pin(ROOT / p) for p in SOURCE_RECEIPTS],
                       solver="16 starts, v2 row handoff, v3 name step, whole-message engine, exact row "
                              "repair after an engine cap or error. Each matched shuffle gets the inherited "
                              "180-second allocation and the first plant's selected proposal.",
                       answer_boundary="Lock evaluator and corpus directories to mode 000 before search. "
                                       "Pass workers solver inputs only and deny answer reads. "
                                       "Push all six decisions before opening answers for grading.",
                       two_session_rule="Check each full worst-case launch bound against the deadline "
                                        "minus a 25-minute closeout reserve. Leave a SESSION1.json handoff "
                                        "if the next case cannot fit and continue in lane 3 under the same freeze. "
                                        "Grade only after all six decisions reach origin main.",
                       rss_limit_bytes=5 << 30, worker_count=1)
    stage_files = [panel.out(name) for name in ("START", "STAGE0_START", "STAGE0", "STAGE1_START",
                   "OPENED_FI0_START", "OPENED_FI_SHUFFLE_START", "STAGE1", "STAGE2_START")]
    commit = panel.publish("Preregister the sealed 57-card 840-letter puzzle panel", path,
                           *task_scripts(), *stage_files, run.WORK / ".gitignore")
    checkpoint_once("PREREGISTRATION_PUSH", status="PUSHED", commit=commit)


def check_freeze():
    panel.confirm(panel.out("PREREGISTRATION"))
    plan = read(panel.out("PREREGISTRATION"))
    assert plan["caps"] == run.bind() and plan["case_order"] == list(panel.ORDER)
    for row in (*plan["code"], *plan["frozen_code"], *plan["source_receipts"], plan["freeze"],
                plan["baseline"], plan["memory_library"], plan["memory_source"], plan["opened_pair"]):
        verify(row)
    return plan


def sealed_draw(plan, end):
    path = panel.out("SEALED_INPUTS")
    if not path.exists():
        intake, timing = draw("sealed", panel.ORDER, plan["generation_cap"], end)
        for row in intake["inputs"].values():
            run.pair_of(row)
        run.checkpoint("SEALED_INPUTS", status="LOCKED_BEFORE_SEARCH", **intake,
                       generation=panel.timing(timing) if timing else None,
                       preregistration_commit=panel.confirm(panel.out("PREREGISTRATION")))
    check_locked("sealed")
    commit = panel.publish("Seal the four 840-letter puzzle plants and matched shuffles", path)
    intake = read(path)
    panel.git("merge-base", "--is-ancestor", intake["preregistration_commit"], commit)
    checkpoint_once("SEALED_INPUTS_PUSH", status="PUSHED", commit=commit)
    return intake


def continuation(remaining, commits, required, available):
    run.checkpoint("SESSION1", status="CONTINUATION_REQUIRED", remaining=remaining,
                   pushed=commits, grading="SEALED", required_awake_seconds=required,
                   available_before_reserve=round(available, 3), reserve_awake_seconds=run.RESERVE,
                   reason=f"{remaining[0].upper()} requires {required} seconds for its full allocations. "
                          f"{available:.1f} seconds remain before closeout.",
                   resume_commands=[
                       'export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"',
                       "python -B scripts/l57_1729_ladder.py resume",
                   ], **elapsed_cpu())


def solve_sealed(plan, intake, end):
    pairs = {tag: run.pair_of(row) for tag, row in intake["inputs"].items()}
    guard("sealed")
    cases, commits = {}, {}
    for offset, label in enumerate(panel.ORDER):
        receipt_path = panel.decision_path(label)
        start_path = f"CASE_{label.upper().replace('-', '_')}_START"
        if not receipt_path.is_file():
            free_disk()
            required = plan["case_launch_bounds"][label]
            if end - awake() < required:
                continuation(list(panel.ORDER[offset:]), commits, required, end - awake())
                return False
            checkpoint_once(start_path, status="RUNNING", case=label, full_allocation_bound=required)
            began = awake()
            case = panel.decide(label, "sealed", RUNG, pairs, cases, plan["caps"], end)
            run.checkpoint(receipt_path.stem, status="BLIND_DECISION", case_label=label,
                           tag=panel.goal(label), case=case, case_awake_seconds=round(awake()-began, 3))
        commits[label] = panel.publish(f"Seal the 840-letter puzzle decision for {label.upper()}",
                                       receipt_path, panel.out(start_path))
        cases[label] = read(receipt_path)["case"]
    os.environ.pop("L57_1729_CLOSED_ANSWERS", None)
    run.checkpoint("STAGE2", status="SIX_DECISIONS_PUSHED", commits=commits, **elapsed_cpu())
    return True


def grade_sealed(plan, intake):
    if panel.out("GRADE").exists():
        return
    marker = read(panel.out("STAGE2"))
    commits = {label: panel.confirm(panel.decision_path(label)) for label in panel.ORDER}
    assert commits == marker["commits"]
    panel.confirm(panel.out("SEALED_INPUTS"))
    cases = {label: read(panel.decision_path(label))["case"] for label in panel.ORDER}
    for case in cases.values():
        verify(case["local_decision"])
    checkpoint_once("GRADE_START", status="RUNNING", free_bytes=free_disk())
    check_locked("sealed")
    set_locked("sealed", False)
    try:
        stats = panel.assess(intake, cases, "sealed", RUNG)
        rule = plan["pass_rule"]
        passed = stats["qualifying"] >= rule["qualifying_plants"] and stats["shuffle_keys"] == 0
        run.checkpoint("GRADE", status="PASS" if passed else "MISS", decision_commits=commits,
                       supplied_letter_benchmark=RUNG if passed else 899, **stats, **elapsed_cpu())
    finally:
        set_locked("sealed", True)


def sealed():
    run.begin(2, run.HARD)
    end = run.hard_end() - run.RESERVE
    preregister()
    plan = check_freeze()
    intake = sealed_draw(plan, end)
    if panel.out("GRADE").exists() or solve_sealed(plan, intake, end):
        grade_sealed(plan, intake)


def alternative():
    end = min(run.begin("2_ALT", run.HARD), run.hard_end() - run.RESERVE)
    output = run.output("opened-840-coverage")
    timing = run.launch("l57_1729_worker.py", ("coverage", output), "opened-840-coverage", 240, end)
    if timing["returncode"] or timing["watchdog"]:
        raise RuntimeError((timing, (ROOT / timing["log"]["path"]).read_text()))
    run.checkpoint("STAGE2_ALTERNATIVE", status="REPORT_ONLY", **read(output),
                   coverage_timing=panel.timing(timing), **elapsed_cpu())


def close():
    from l57_1729_close import closeout

    closeout()


def proceed():
    if read(panel.out("STAGE1"))["status"] == "PASS":
        sealed()
    elif not panel.out("STAGE2_ALTERNATIVE").exists():
        alternative()
    close()


def resume():
    session = read(panel.out("SESSION1"))
    assert session["status"] == "CONTINUATION_REQUIRED"
    if not panel.out("RESUME_START").exists():
        write(panel.out("RESUME_START"), dict(start_utc=utc(), start_awake=awake(),
                                             hard_awake_seconds=run.HARD, free_bytes=free_disk()))
    proceed()


COMMANDS = {"opened": opened, "proceed": proceed, "resume": resume, "close": close}

if __name__ == "__main__":
    run.initialize()
    COMMANDS[sys.argv[1]]()
