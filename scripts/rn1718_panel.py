"""Freeze, generate, solve, and grade the fresh 57-card practice panel."""
import os
from pathlib import Path
import sys

import hf1715_run as v2
import hl1712_run as baseline
import rn1718_run as run
import sp1710_fresh as frozen
import sp1710_run as historical
from ft1578_runtime import GIB, ROOT, awake, pin, read, verify

TAGS = baseline.PANEL
RESERVE = 1500
RULE = dict(qualifying_plants=3, minimum_correct=1007, total=1027,
            require_legal_key=True, exact_reencryptions=9, certify_every_residual=True,
            shuffles_with_key=0, full_shuffle_budget=True,
            scope="Synthetic practice with 960 supplied letters")


def publish(title, paths):
    v2.hard_end = run.hard_end
    return v2.publish(title, paths)


def check_publication(label, filename):
    v2.hard_end = run.hard_end
    receipt = read(run.OUT / f"{label}_PUSH.json")
    commit = receipt["commit"]
    path = run.OUT / filename
    v2.match_commit(commit, path)
    v2.git("merge-base", "--is-ancestor", commit, "refs/remotes/origin/main")
    return commit, read(path)


def preregister():
    from rn1718_names import NAME_CAP, settings

    opened = read(run.OUT / "STAGE1.json")
    if opened["english_qualifying"] == 0:
        run.checkpoint("STAGE2", status="UNRUN_NO_OPENED_ENGLISH_READ", reason=opened["cause"])
        return
    end = run.begin("1", 4500)
    inherited = v2.verify_baseline()
    v2.match_commit("29ac2f62b", run.OLD / "PREREGISTRATION.json")
    reference = read(run.OLD / "PREREGISTRATION.json")
    for spec in reference["code"]:
        verify(spec)
    cap_v2 = reference["forecast_awake_seconds"]
    cap_v3 = cap_v2 + len(TAGS) * NAME_CAP
    code = [pin(path) for path in sorted((ROOT / "scripts").glob("rn1718_*.py"))]
    v3_freeze = None
    if opened["status"] == "PASS_V3":
        run.checkpoint("FREEZE_V3", status="FROZEN_AFTER_OPENED_PASS", code=code,
                       v2=pin(run.OLD / "PREREGISTRATION.json"), caps=inherited["caps"],
                       name_step=settings(), opened=pin(run.OUT / "STAGE1.json"),
                       change=pin(run.OUT / "CHANGE.json"))
        v3_freeze = pin(run.OUT / "FREEZE_V3.json")
    left = run.hard_end() - awake()
    use_v3 = v3_freeze is not None and cap_v3 + RESERVE <= left
    pipeline, forecast = ("v3", cap_v3) if use_v3 else ("v2", cap_v2)
    if forecast + RESERVE > left:
        run.checkpoint("STAGE2", status="UNRUN_TIME_LIMIT", forecast=forecast, reserve=RESERVE)
        return
    plan = run.checkpoint(
        "PREREGISTRATION", status="FROZEN_BEFORE_PACKET_GENERATION",
        pipeline=pipeline, v3_passed_opened=opened["status"] == "PASS_V3",
        forecast_awake_seconds=forecast, v3_forecast_awake_seconds=cap_v3,
        reserve_awake_seconds=RESERVE, code=code,
        v2=pin(run.OLD / "PREREGISTRATION.json"),
        baseline=pin(run.BASE / "FREEZE.json"), baseline_commit=v2.FREEZE_COMMIT,
        opened=pin(run.OUT / "STAGE1.json"), change=pin(run.OUT / "CHANGE.json"),
        v3_freeze=v3_freeze, name_step=settings() if use_v3 else None, caps=inherited["caps"],
        cards=57, supplied=960, tags=TAGS, pass_rule=RULE, worker_count=1,
        rss_limit_bytes=5*GIB,
        generator="1712 draw and shuffler, two eligible local editions of each language, "
                  "fresh 63-bit OS entropy per base seed, distinct full source texts verified",
        sequence="16 proposals, v2 (and v3 name step if selected), engine per plant. "
                 "Full matched shuffles, then 1708 repair on capped or errored engines.",
        answer_boundary="Only solver packets and roots reach blind workers; evaluator directory "
                        "is guarded during solves. Publish all decisions before grading.")
    assert awake() < end
    paths = [ROOT / row["path"] for row in plan["code"]]
    paths.extend(run.OUT / f"{label}.json" for label in (
        "START", "STAGE0_START", "STAGE0", "STAGE1_START", "DIAGNOSIS", "CHANGE", "STAGE1",
        "PREREGISTRATION"))
    if v3_freeze:
        paths.append(ROOT / v3_freeze["path"])
    commit = publish(f"Preregister step 1718 fresh 57-card practice with {pipeline}",
                     [*paths, run.WORK / ".gitignore"])
    run.checkpoint("PREREGISTRATION_PUSH", status="PUSHED", commit=commit, pipeline=pipeline)


def generate():
    prereg_commit, plan = check_publication("PREREGISTRATION", "PREREGISTRATION.json")
    end = run.begin(2, run.LIMIT)
    if end - awake() < plan["forecast_awake_seconds"] + RESERVE:
        run.checkpoint("STAGE2", status="UNRUN_TIME_LIMIT", current="before generation",
                       forecast=plan["forecast_awake_seconds"], reserve=RESERVE)
        return
    intake_path = run.WORK / "sealed-intake.json"
    timing = run.launch("rn1718_worker.py", ("generate", intake_path),
                        "sealed-generation", 240, end - RESERVE)
    assert historical.good(timing), timing
    intake = read(intake_path)
    assert intake["fresh_text_checked"] and intake["distinct_public_editions"]
    seal = run.checkpoint("SEALED_INPUTS", status="SEALED_BEFORE_SOLVE", **intake,
                          generation=timing, preregistration_commit=prereg_commit,
                          local_intake=pin(intake_path))
    assert set(seal["inputs"]) == {tag + tail for tag in TAGS for tail in ("", "-shuffle")}
    commit = publish("Commit hashes for the eight fresh step 1718 practice packets",
                     [run.OUT / f"{name}.json" for name in
                      ("STAGE2_START", "PREREGISTRATION_PUSH", "SEALED_INPUTS")])
    run.checkpoint("INPUTS_PUSH", status="PUSHED", commit=commit, preregistration_commit=prereg_commit)


def protect_vault():
    vault = run.WORK / "sealed-evaluator"

    def guard(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, Path)):
            if Path(os.fsdecode(args[0])).resolve().is_relative_to(vault):
                raise PermissionError("Fresh practice answers are closed during solving")

    sys.addaudithook(guard)


def solve():
    prereg_commit, plan = check_publication("PREREGISTRATION", "PREREGISTRATION.json")
    input_commit, seal = check_publication("INPUTS", "SEALED_INPUTS.json")
    end = run.begin(2, run.LIMIT) - 120
    left = run.hard_end() - awake()
    if left < plan["forecast_awake_seconds"] + RESERVE:
        run.checkpoint("STAGE2", status="UNRUN_TIME_LIMIT", current="before solving",
                       forecast=plan["forecast_awake_seconds"], reserve=RESERVE,
                       input_commit=input_commit)
        return
    protect_vault()
    nonce = "fresh-"
    pairs = {nonce+tag: run.pair_of(row) for tag, row in seal["inputs"].items()}
    caps = run.bind()
    assert caps == plan["caps"] and tuple(plan["tags"]) == TAGS
    for spec in (*plan["code"], plan["baseline"], plan["v2"], plan["change"]):
        verify(spec)
    for spec in read(ROOT / plan["v2"]["path"])["code"]:
        verify(spec)
    if plan["pipeline"] == "v3":
        from rn1718_names import settings

        assert read(ROOT / verify(plan["v3_freeze"])["path"])["name_step"] == settings()
    decisions = {}

    def checkpoint():
        run.checkpoint("SOLVER_PROGRESS", status="SOLVER_ONLY", cases=decisions)

    for tag in TAGS:
        label = nonce+tag
        pair = pairs[label]
        selected = frozen.select(label, pair, end)
        assert selected["complete"] and selected["proposal"]
        assert all(row["timing"]["cap_awake_seconds"] == caps["proposal"] for row in selected["scores"])
        selected = v2.handoff(label, pair, selected, end)
        if plan["pipeline"] == "v3":
            selected = run.rename(label, pair, selected, end)
        primary = frozen.primary(label, pair, selected, end)
        assert primary["timing"]["cap_awake_seconds"] == caps["engine"]
        decisions[tag] = dict(selection=selected, primary=primary)
        checkpoint()
    for tag in TAGS:
        decisions[tag+"-shuffle"] = v2.matched_shuffle(nonce+tag, pairs, decisions[tag]["selection"],
                                                        caps["shuffle"], end)
        checkpoint()
    for tag in TAGS:
        case = decisions[tag]
        if case["primary"]["status"] in ("TIME_CAP", "ERROR"):
            label = nonce+tag
            first = run.file_of(case["selection"]["first"])
            repair = historical.run_proof(label, "repair", f"{label}.repair", caps["repair"], end,
                                          pair=pairs[label], first=first)
            assert repair["timing"]["cap_awake_seconds"] == caps["repair"]
            case["repair"] = repair
            checkpoint()

    run.checkpoint("SEALED_DECISIONS", status="COMPLETE_BEFORE_ANSWERS", cases=decisions,
                   pipeline=plan["pipeline"], input_commit=input_commit, preregistration_commit=prereg_commit)
    commit = publish("Seal all step 1718 plant and shuffle decisions before grading",
                     [run.OUT / "INPUTS_PUSH.json", run.OUT / "SEALED_DECISIONS.json"])
    run.checkpoint("DECISIONS_PUSH", status="PUSHED", commit=commit)


def grade():
    commit, decision = check_publication("DECISIONS", "SEALED_DECISIONS.json")
    _, intake = check_publication("INPUTS", "SEALED_INPUTS.json")
    assert decision["status"] == "COMPLETE_BEFORE_ANSWERS"
    assert set(decision["cases"]) == set(intake["inputs"])
    rows = baseline.grade_panel(intake, decision["cases"], TAGS)
    for tag, row in rows["plants"].items():
        selection = decision["cases"][tag]["selection"]
        for stage in ("handoff", "name_step"):
            step = selection.get(stage, {})
            row["cpu_seconds"] += step.get("timing", {}).get("cpu_seconds", 0)
            row[stage] = {key: step[key] for key in ("status", "before", "after") if key in step}
        row["cpu_seconds"] = round(row["cpu_seconds"], 3)
    shuffles = rows["shuffles"]
    groups = {verdict: [tag for tag, row in shuffles.items() if row["status"] == verdict]
              for verdict in ("PROVED_KEYLESS", "TIME_CAP", "LEGAL_KEY")}
    assert sum(map(len, groups.values())) == len(shuffles) == 4
    passed = rows["qualifying"] >= RULE["qualifying_plants"] and not groups["LEGAL_KEY"]
    run.checkpoint("STAGE2", status="PASS_PRACTICE" if passed else "DID_NOT_PASS",
                   pipeline=decision["pipeline"], decision_commit=commit, **rows,
                   exhausted_shuffles=groups["PROVED_KEYLESS"], capped_shuffles=groups["TIME_CAP"],
                   legal_shuffles=groups["LEGAL_KEY"])
