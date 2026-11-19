"""Verify and freeze one selected order, then run the opened English panel."""
from collections import deque
from pathlib import Path
import subprocess
import sys

from sc1409_replay_io import pin, read, verify
from w4e1476_inputs import generator, make_plant
from w4e1476_run import PREVIOUS, archived_answer, checked, commit, git, grade, output, packet, root, run_root, solve_job
from w4e1476_watch import Job, OUT, PYTHON, checkpoint, remaining, setup, solo, supervise

COST = 1200
LIMIT = 400


def checkpoint_start(stage, **fields):
    if remaining() <= 240:
        raise TimeoutError(f"Insufficient awake time to start stage {stage}")
    return checkpoint(f"STAGE{stage}_START", status="STARTED", **fields)


def committed(name):
    path = OUT / f"{name}.json"
    assert path.read_bytes() == git("show", f"HEAD:{path}")
    return read(path)


def sealed_choice(tag, capture, child):
    from cl1466_engine import load_case
    from lr1434_score import Model, select
    from pf1451_pool import score_config
    from w4e1476_watch import GIB

    if capture is None:
        return None
    result = read(verify(capture)["path"])
    records = [row for row in result["certificates"]
               if row["seconds"] + result["solver_startup_seconds"] <= child["budget_seconds"]
               and row["peak_rss_bytes"] < 4 * GIB]
    chosen = select(Model(load_case(packet(tag))), records, score_config()["thresholds"])[0]["C1"]
    return None if chosen is None else records[chosen]["text_sha256"]


def stage2():
    selection = read(OUT / "STAGE1.json")["selection"]
    fix = selection["fix"]
    checkpoint_start(2, fix=fix)
    toy_output = output("exact_toys")
    toy_child = checked(solo(Job("exact_toys", 240, lambda _: [
        PYTHON, "-B", "scripts/w4e1476_toys.py", fix, toy_output,
    ])))
    toys = read(toy_output)
    assert toys["status"] == "PASS"
    checkpoint("TOYS", **toys, output=pin(toy_output), child=toy_child)

    def lane(case):
        tag = "exact_" + case
        child = yield solve_job(tag, case, case[0], setting=fix)
        result = grade(tag, case, child, archived_answer(case), case[0])
        checkpoint("GRADE_" + tag, **result)
        return result

    results = supervise(A_fi=lane("A_fi"), C_fi=lane("C_fi"))
    passed = all(row["C1"] and row["C1"]["correct"] == 1027 for row in results.values())
    checkpoint("STAGE2", status="PASS" if passed else "FAIL_FINNISH_CONTROL",
               chosen=selection, toys=pin(OUT / "TOYS.json"), controls=results)
    if not passed:
        return
    scripts = sorted(Path("scripts").glob("w4e1476_*.py"))
    checkpoint("FIX_FREEZE", status="FROZEN_BEFORE_NEW_ENGLISH_GENERATION", fix=fix,
               scripts=[pin(path) for path in scripts], historical_freeze=pin(PREVIOUS / "FREEZE.json"),
               oracle_result=pin(OUT / "STAGE1.json"), validation=pin(OUT / "STAGE2.json"),
               seeds=pin(OUT / "DEV_SEEDS.json"), solver_seed=1409, text_limit=LIMIT,
               seconds_per_case=COST, score="C1 unchanged", engine_rung="C",
               source_information="Solver receives only puzzle packet and native 449-character root domains")
    files = [*scripts, *sorted(OUT.glob("*.json"))]
    revision = commit("Freeze the selected W4 English search order", files)
    print(f"Fix freeze commit {revision}", flush=True)


def stage3():
    eligible = read(OUT / "STAGE2.json")["status"] == "PASS"
    if eligible:
        freeze = committed("FIX_FREEZE")
        for item in (*freeze["scripts"], freeze["historical_freeze"], freeze["oracle_result"],
                     freeze["validation"], freeze["seeds"]):
            verify(item)
    else:
        freeze = {}
    spec = committed("DEV_SEEDS")
    fix = freeze.get("fix")
    checkpoint_start(3, fix=fix, seconds_per_case=COST, cap_texts=LIMIT, fix_eligible=eligible)
    previous = read(PREVIOUS / "FREEZE.json")
    generator_pin = read(OUT / "GENERATOR_PIN.json")
    for item in generator_pin["files"]:
        location = Path(verify(item)["path"])
        assert location.read_bytes() == git("show", f'{generator_pin["commit"]}:{location}')
    gen = generator(previous["sampler"])
    inputs, answers = {}, {}
    for label, seeds in spec["new_plants"].items():
        _, answer, details = make_plant(gen, label, language="en", source=previous["source_pins"]["en"], **seeds)
        answers[label] = details["answer"]
        assert details["text_sha256"] not in {item["text_sha256"] for item in inputs.values()}
        inputs[label] = details
        # Explicitly keep the answer in the evaluator area until all outputs are sealed.
        Path(answers[label]["path"]).chmod(0)
        assert len(answer["plaintext"]) == 9
    del answer
    try:
        tags = (*inputs, "A_en") if eligible else tuple(inputs)
        for tag in tags:
            run_root(tag, "C")
        checkpoint("DEV_INPUTS", status="READY", new_plants=inputs,
                   generator=pin(OUT / "GENERATOR_PIN.json"),
                   roots={tag: pin(root(tag, "C")) for tag in (
                       (*inputs, *spec["fixed_plant_labels"]) if eligible else inputs)})
        jobs = deque([
            ("control", "new_en_C1"), ("control", "new_en_C2"), ("control", "new_en_A"),
        ])
        omitted = []
        if eligible:
            jobs.extend((("fix", "C_en"), ("fix", "A_en"), ("fix", "new_en_C1"), ("fix", "new_en_C2"),
                         ("fix", "new_en_A"), ("fix", "C_fi")))
            if remaining() < 5 * COST + 420:
                jobs.remove(("fix", "new_en_A"))
                omitted.append(dict(arm="fix", case="new_en_A", reason="Awake time forecast"))
        raw = {}

        def lane():
            while jobs:
                arm, case = jobs.popleft()
                name = f"{arm}_{case}"
                child = yield solve_job(name, case, "C", setting=fix if arm == "fix" else "O0")
                capture = output(name)
                digest = pin(capture) if capture.exists() else None
                raw[name] = dict(arm=arm, case=case, child=child, output=digest,
                                 C1_text_sha256=sealed_choice(case, digest, child))
                checkpoint("SEALED_" + name, status="SEARCH_FINISHED", **raw[name])

        supervise(first=lane(), second=lane())
        seal = checkpoint("DEV_OUTPUT_SEAL", status="SEALED_BEFORE_GRADING", outputs=raw, omitted=omitted)
    finally:
        for item in answers.values():
            Path(item["path"]).chmod(0o600)
    reports = {}
    for name, row in seal["outputs"].items():
        tag = row["case"]
        answer = read(verify(answers[tag])["path"]) if tag in answers else archived_answer(tag)
        if row["output"]:
            verify(row["output"])
        reports[name] = grade(name, tag, row["child"], answer, "C")
        selected = reports[name]["C1"]
        assert (None if selected is None else selected["text_sha256"]) == row["C1_text_sha256"]
    if not eligible:
        checkpoint("STAGE3", status="CONTROLS_ONLY_FIX_BLOCKED", cases=reports,
                   reason="Freezing the fix requires exact C1 on both Finnish controls",
                   new_control_passes=sum(row["pass_98"] for row in reports.values()), new_control_cases=len(reports))
        return
    english = ("A_en", "C_en", *inputs)
    new_paired = [tag for tag in inputs if f"fix_{tag}" in reports]
    fix_passes = sum(reports[f"fix_{tag}"]["pass_98"] for tag in english if f"fix_{tag}" in reports)
    matched_fix = sum(reports[f"fix_{tag}"]["pass_98"] for tag in new_paired)
    matched_control = sum(reports[f"control_{tag}"]["pass_98"] for tag in new_paired)
    fi = reports["fix_C_fi"]["C1"]
    fi_exact = fi is not None and fi["correct"] == 1027
    passed = fix_passes >= 3 and fi_exact and matched_fix > matched_control
    checkpoint("STAGE3", status="PASS" if passed else "FAIL", fix=fix, cases=reports,
               fix_english_passes=fix_passes, fix_english_cases=sum(f"fix_{tag}" in reports for tag in english),
               matched_new_fix_passes=matched_fix, matched_new_control_passes=matched_control,
               new_paired_cases=new_paired, finnish_exact=fi_exact, omitted=omitted)


if __name__ == "__main__":
    setup()
    {"stage2": stage2, "stage3": stage3}[sys.argv[1]]()
