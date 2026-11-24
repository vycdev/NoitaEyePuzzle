"""Run the opened ladder, publish the freeze, and keep sealed search and grading separate."""
import stat
import sys

from fl1714_develop import cpu_seconds
from nj1606_prepare import cuts_for

import ld1719_oracle as oracle
import ld1719_pipeline as pipeline
from ld1719_packets import RUNGS, build_plant, build_shuffle, choose_sources, generate, prepare_sealed, tag_for
from ld1719_runtime import (
    BASE, CLOSEOUT, EVALUATOR, HISTORY, OUT, ROOT, START, V2, V2_DIR, WORK, at, awake,
    checkpoint, hard_end, match_commit, pin, publish, read, setup, stage, verify,
)
from ld1719_sources import LABELS, source_receipt

FORECAST_MARGIN = 1.10
FORECAST_RESERVE = 1500


def receipt(name):
    return OUT / f"ld1719_{name}.json"


def pair(entry):
    return tuple(at(entry[field]) for field in ("packet", "root"))


def classify(controls):
    return dict(
        exhausted=[tag for tag, row in controls.items() if row["status"] == "EXHAUSTED"],
        capped=[tag for tag, row in controls.items() if row["status"] == "TIME_CAP"],
        proved_keyless=[tag for tag, row in controls.items() if row["status"] == "PROVED_KEYLESS"],
        legal_key=[tag for tag, row in controls.items() if row["status"] == "LEGAL_KEY"],
    )


def opened(*, late=False):
    assert read(receipt("STAGE0"))["status"] == "PASS"
    existing = read(receipt("STAGE1"))
    if existing:
        return existing
    if late:
        end = stage("1_RESUME", hard_end() - CLOSEOUT - 300)
    else:
        end = stage(1)
    caps = pipeline.bind()
    controls_budget = 2 * (caps["shuffle_cap"] + 4)
    cuts = {str(rung): cuts_for(rung) for rung in RUNGS}
    assert all(a > b for a, b in zip(*cuts.values(), strict=True))
    continued = read(receipt("OPENED_PROGRESS")) or {}
    cases, controls = continued.get("cases", {}), continued.get("shuffles", {})
    works = choose_sources("opened", end - controls_budget)

    def save():
        checkpoint("OPENED_PROGRESS", status="OPENED_ONLY", cases=cases, shuffles=controls)

    labels = LABELS["opened"]
    plants = {label: generate("opened", label, works[label]) for label in labels}
    reached = None
    shared = []
    blocked = continued.get("blockers", [])
    if late:
        blocked.append("The hard limit required reserving 300 awake seconds for freeze and sealed intake, "
                       "plus both matched controls at 840 and, if needed, at 899.")
    for rung in RUNGS:
        reached = rung
        plant_end = end - controls_budget * (1 + bool(shared))
        if late and rung == 840:
            plant_end -= 120   # Opened-only comparison time after the controls.
        primary_end = plant_end - 240 if late and rung == 840 else plant_end
        tags = [tag_for("opened", label, rung) for label in labels]
        for tag, label in zip(tags, labels, strict=True):
            case = cases.setdefault(tag, {})
            try:
                full, truth, answer = plants[label]
                if "input" not in case:
                    entry, checks = build_plant(full, truth, tag, rung, label[:2], plant_end)
                    case.update(input=entry, generation=checks, answer=answer)
                    save()
                inputs = pair(case["input"])
                if "selection" not in case:
                    case["selection"] = pipeline.start(tag, inputs, plant_end)
                    save()
                if "primary" not in case:
                    case["primary"] = pipeline.primary(tag, inputs, case["selection"], primary_end)
                    if case["primary"]["timing"]["cap_awake_seconds"] < caps["primary_plant_cap"]:
                        blocked.append(f"{tag} primary received a shortened allocation")
                    save()
            except TimeoutError as exc:
                blocked.append(str(exc))
        for index, (tag, label) in enumerate(zip(tags, labels, strict=True)):
            case = cases[tag]
            if "primary" not in case or "grade" in case:
                continue
            try:
                case_end = plant_end
                if late and rung == 840:
                    outstanding = sum(cases[t].get("primary", {}).get("status") in ("TIME_CAP", "ERROR")
                                      for t in tags[index:] if "grade" not in cases[t])
                    if outstanding > 1:
                        case_end = awake() + (plant_end - awake()) / outstanding
                pipeline.finish(tag, pair(case["input"]), case, caps, case_end)
                if ("repair" in case
                        and case["repair"]["timing"]["cap_awake_seconds"] < caps["fallback_plant_cap"]
                        and case["repair"]["status"] == "TIME_CAP"):
                    blocked.append(f"{tag} repair capped under a shortened allocation")
            except TimeoutError as exc:
                blocked.append(str(exc))
            data, truth = read(at(case["input"]["packet"])), plants[label][1]
            case["grade"] = pipeline.grade(case, data, truth, tag)
            guess = read(at(case["selection"]["proposal"]))
            case["wrong_rows"] = sum(a != b for a, b in zip(guess["T"], truth["T"], strict=True))
            case["wrong_names"] = sum(a != b for a, b in zip(guess["q"], truth["q"], strict=True))
            case["cpu_seconds"] = cpu_seconds({k: v for k, v in case.items() if k != "generation"})
            save()
        if not all(cases[tag].get("grade", {}).get("qualifying") for tag in tags):
            break
        shared.append(rung)

    for rung in dict.fromkeys([reached, *reversed(shared)]):
        for label in labels:
            tag = tag_for("opened", label, rung)
            null = f"{tag}-shuffle"
            if null in controls or "selection" not in cases[tag]:
                continue
            case = cases[tag]
            entry = build_shuffle(tag, rung, label[:2], plants[label][1]["draw"]["seeds"]["shuffle"])
            try:
                result = pipeline.solve_shuffle(tag, pair(entry), case["selection"], caps, pair(case["input"]), end)
            except TimeoutError as exc:
                blocked.append(str(exc))
                continue
            controls[null] = dict(result, input=entry)
            save()
        statuses = [controls.get(f"{tag_for('opened', label, rung)}-shuffle", {}).get("status")
                    for label in labels]
        if rung in shared and all(s in ("TIME_CAP", "PROVED_KEYLESS", "EXHAUSTED") for s in statuses):
            lowest = rung
            break
    else:
        lowest = None

    misses = [(tag, case) for tag, case in cases.items() if "grade" in case and
              not case["grade"]["qualifying"] and "oracle" not in case]
    for index, (tag, case) in enumerate(misses):
        try:
            diagnostic_end = awake() + (end - awake()) / (len(misses) - index)
            case["oracle"] = oracle.run(tag, pair(case["input"]), at(case["answer"]), case, diagnostic_end)
        except TimeoutError as exc:
            blocked.append(str(exc))
        save()

    sums = classify(controls)
    return checkpoint("STAGE1", status="COMPLETE" if not blocked else "AWAKE_LIMIT",
                      target_awake_seconds=5400, cuts=cuts, cases=cases, shuffles=controls,
                      shuffle_counts=sums, lowest_tested=reached, lowest_joint_read=min(shared, default=None),
                      lowest_eligible=lowest, blockers=blocked, source_commitment=pin(source_receipt("opened")),
                      cpu_seconds=cpu_seconds([cases, controls]))


def owned_scripts():
    return sorted((ROOT / "scripts").glob("ld1719_*.py"))


def freeze():
    ladder = read(receipt("STAGE1"))
    if ladder["lowest_eligible"] is None:
        return
    previous = read(receipt("FREEZE_PUSH"))
    if previous:
        match_commit(previous["commit"], receipt("FREEZE"))
        return previous
    stage(2)
    rung = ladder["lowest_eligible"]
    base, v2 = read(BASE), read(V2)
    match_commit("e8f1df55d", BASE)
    match_commit("29ac2f62b", V2)
    ladder_dependencies = [ROOT / "scripts" / name for name in (
        "fl1714_develop.py", "fl1714_packets.py", "fl1714_sources.py", "ft1578_runtime.py",
        "hl1712_oracle.py", "hl1712_run.py",
    )]
    dependencies = {row["path"]: row for row in base["code"] + v2["code"]}
    dependencies.update({row["path"]: row for row in map(pin, owned_scripts() + ladder_dependencies)})
    checkpoint("FREEZE", status="FROZEN_BEFORE_FRESH_DRAW", supplied=rung, cuts=cuts_for(rung),
               cards=43, law="L1249", total_letters=1027,
               parent=pin(BASE), parent_revision="e8f1df55d",
               reranker=pin(V2_DIR / "CHANGE.json"), reranker_registration=pin(V2), reranker_revision="29ac2f62b",
               budgets=base["screen"], reranker_awake_seconds=60,
               sequence=("1710 unchanged engine and exact repair. On a capped exact repair, run 1715 "
                         "reranking once. Repeat engine and, if needed, repair only on a strict supplied-read gain. "
                         "One full-budget matched shuffle per language on the stage's first plant of that language."),
               starts=base["starts"], selector=base["selector"], workers=1,
               forecast=dict(
                   method="Twice the larger of each language's opened duration and the slowest archived "
                          "1710 plant, with margin, both full shuffle budgets and a separate contingency.",
                   plant_margin=FORECAST_MARGIN, extra_reserve_seconds=FORECAST_RESERVE),
               dependencies=list(dependencies.values()),
               assets=read(receipt("STAGE0"))["assets"],
               sources=dict(public_route="step 1714", draw="independent evaluator-only system-random seeds",
                            languages=LABELS["sealed"], exclude_used_by=[1695, 1699, 1705, 1708, 1710, 1719]),
               acceptance=dict(min_plants=3, plants=4, min_letters=1007, messages=9, shuffles=2,
                               no_shuffle_key=True, require_full_shuffle_allocation=True,
                               residuals="Legal keys replay identical whole ciphertext in both directions.",
                               null_reporting=["exhausted", "capped", "proved_keyless"],
                               owner_gate_credit=0),
               answer_boundary="Separate evaluator directory. Answer and source receipts have zero read "
                               "permission until the decision commit is pushed. Workers use input allowlists.",
               opened=pin(receipt("STAGE1")), solver_command="python -B scripts/ld1719_run.py sealed-solve",
               grader_command="python -B scripts/ld1719_run.py sealed-grade")
    paths = [START, receipt("STAGE0_START"), receipt("STAGE0"), receipt("STAGE1_START"),
             receipt("STAGE1"), receipt("STAGE2_START"), receipt("FREEZE"), WORK / ".gitignore",
             *owned_scripts()]
    commit = publish(paths, f"Freeze the {rung}-letter 43-card practice ladder panel")
    return checkpoint("FREEZE_PUSH", status="PUSHED", commit=commit, freeze=pin(receipt("FREEZE")))


def published(name, file):
    record = read(receipt(name))
    assert record["status"] == "PUSHED"
    match_commit(record["commit"], receipt(file))
    return record


def forecast(freeze, ladder):
    archived = read(HISTORY / "SEALED_DECISIONS.json")["cases"]
    historical = max(
        sum(row["timing"]["awake_seconds"] for row in case["selection"]["scores"])
        + case["primary"]["timing"]["awake_seconds"]
        for case in archived.values() if "primary" in case
    )
    rung = freeze["supplied"]
    by_lang = {}
    for label in LABELS["opened"]:
        case = ladder["cases"][tag_for("opened", label, rung)]
        timings = [s["timing"]["awake_seconds"] for s in case["selection"]["scores"]]
        for phase in (case, case.get("v2", {})):
            timings.extend(phase[k]["timing"]["awake_seconds"] for k in ("primary", "repair") if k in phase)
        if "handoff" in case["selection"]:
            timings.append(case["selection"]["handoff"]["timing"]["awake_seconds"])
        by_lang[label[:2]] = round(max(historical, sum(timings)) * FORECAST_MARGIN, 2)
    shuffles = 2 * freeze["budgets"]["shuffle_cap"]
    contingency = FORECAST_RESERVE
    return dict(plant_awake_seconds_per_language=by_lang, shuffle_awake_seconds=shuffles,
                additional_awake_reserve=contingency,
                forecast_awake_seconds=2 * sum(by_lang.values()) + shuffles + contingency)


def evaluator_files(intake):
    receipts = [*intake["answer_commitments"].values(), intake["source_commitment"]]
    for spec in receipts:
        path = ROOT / spec["path"]
        assert path.is_relative_to(EVALUATOR)
        yield path


def sealed_prepare():
    if read(receipt("STAGE3")) is not None:
        return
    published("FREEZE_PUSH", "FREEZE")
    end = stage(3)
    frozen = read(receipt("FREEZE"))
    if read(receipt("INPUT_PUSH")) is None:
        choose_sources("sealed", end)
        bundle = prepare_sealed(frozen["supplied"], end)
        checkpoint("SEALED_INPUTS", status="SEALED_BEFORE_SEARCH", protocol=pin(receipt("FREEZE")), **bundle)
        commit = publish([receipt("FREEZE_PUSH"), receipt("STAGE3_START"), receipt("SEALED_INPUTS")],
                         "Seal four 43-card practice plants and two matched shuffles")
        checkpoint("INPUT_PUSH", status="PUSHED", commit=commit)
    intake = read(receipt("SEALED_INPUTS"))
    for path in evaluator_files(intake):
        path.chmod(0o000)
    estimate = forecast(frozen, read(receipt("STAGE1")))
    remaining = hard_end() - CLOSEOUT - awake()
    run = remaining >= estimate["forecast_awake_seconds"]
    checkpoint("SEALED_FORECAST", status="SEARCH_FITS" if run else "DEFERRED_UNOPENED_AWAKE_LIMIT",
               available_awake_seconds=round(remaining, 3), **estimate)
    if not run:
        checkpoint("STAGE3", status="DEFERRED_UNOPENED_AWAKE_LIMIT",
                   unopened_tags=list(intake["inputs"]), forecast=pin(receipt("SEALED_FORECAST")))


def sealed_solve():
    assert read(receipt("SEALED_FORECAST"))["status"] == "SEARCH_FITS"
    freeze_commit = published("FREEZE_PUSH", "FREEZE")["commit"]
    input_commit = published("INPUT_PUSH", "SEALED_INPUTS")["commit"]
    protocol, intake = read(receipt("FREEZE")), read(receipt("SEALED_INPUTS"))
    assert all(stat.S_IMODE(path.stat().st_mode) == 0 for path in evaluator_files(intake))
    verify(intake["protocol"])
    for spec in [*protocol["dependencies"], *protocol["assets"].values()]:
        verify(spec)
    end = hard_end() - CLOSEOUT
    caps = pipeline.bind()
    tags = intake["tags"]
    pairs = {tag: pair(entry) for tag, entry in intake["inputs"].items()}
    decisions = {}

    def save():
        checkpoint("SEALED_PROGRESS", status="SOLVER_ONLY", cases=decisions)

    plant_end = end - 2 * (caps["shuffle_cap"] + 4)
    for tag in tags:
        selection = pipeline.start(tag, pairs[tag], plant_end)
        primary = pipeline.primary(tag, pairs[tag], selection, plant_end)
        decisions[tag] = dict(selection=selection, primary=primary)
        save()
    for tag in tags[:2]:
        null = tag + "-shuffle"
        decisions[null] = pipeline.solve_shuffle(tag, pairs[null], decisions[tag]["selection"],
                                                  caps, pairs[tag], end)
        save()
    for tag in tags:
        pipeline.finish(tag, pairs[tag], decisions[tag], caps, end)
        save()
    for tag in tags:
        case = decisions[tag]
        assert all(s["timing"]["cap_awake_seconds"] == caps["proposal_cap"]
                   for s in case["selection"]["scores"])
        for arm in (case, case.get("v2", {})):
            for route, nominal in (("primary", "primary_plant_cap"), ("repair", "fallback_plant_cap")):
                if route in arm:
                    assert arm[route]["timing"]["cap_awake_seconds"] == caps[nominal], tag
    checkpoint("SEALED_DECISIONS", status="SEALED_BEFORE_GRADING", complete=True, cases=decisions,
               freeze_commit=freeze_commit, input_commit=input_commit,
               input_seal=pin(receipt("SEALED_INPUTS")))
    commit = publish([receipt("INPUT_PUSH"), receipt("SEALED_FORECAST"), receipt("SEALED_DECISIONS")],
                     "Seal the blind 43-card lower-rung decisions")
    checkpoint("DECISIONS_PUSH", status="PUSHED", commit=commit)


def sealed_grade():
    decision_commit = published("DECISIONS_PUSH", "SEALED_DECISIONS")["commit"]
    seal = read(receipt("SEALED_DECISIONS"))
    assert seal["complete"]
    intake = read(at(seal["input_seal"]))
    for path in evaluator_files(intake):
        path.chmod(0o600)
    tags, cases = intake["tags"], seal["cases"]
    assert set(cases) == set(intake["inputs"])
    results = {}
    for tag in tags:
        row = pipeline.grade(cases[tag], read(at(intake["inputs"][tag]["packet"])),
                             read(at(intake["answer_commitments"][tag])), tag)
        results[tag] = row | dict(cpu_seconds=cpu_seconds(cases[tag]))
    controls = {tag: cases[tag] for tag in cases if tag.endswith("-shuffle")}
    verdicts = classify(controls)
    assert sum(map(len, verdicts.values())) == len(controls) == 2
    count = sum(row["qualifying"] for row in results.values())
    if count >= 3 and not verdicts["legal_key"]:
        status = "PASS_PRACTICE"
    else:
        status = "DID_NOT_PASS"
    return checkpoint("STAGE3", status=status, qualifying=count, grades=results,
                      shuffles=verdicts, cpu_seconds=cpu_seconds(cases), decision_commit=decision_commit)


def main(action):
    setup()
    dispatch = dict(preflight=lambda: pipeline.preflight(read(START)), opened=opened, freeze=freeze)
    dispatch.update({"opened-late": lambda: opened(late=True), "sealed-prepare": sealed_prepare,
                     "sealed-solve": sealed_solve, "sealed-grade": sealed_grade})
    dispatch[action]()


if __name__ == "__main__":
    main(sys.argv[1])
