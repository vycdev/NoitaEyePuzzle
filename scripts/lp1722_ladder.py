"""Run the opened bilingual ladder and publish the fresh panel in order."""
from collections import Counter
from contextlib import contextmanager
import os
from pathlib import Path
import sys

import hf1715_run as v2
import hl1712_run as baseline
import lp1722_run as run
from lp1722_packets import cuts_for, labels_for, tag_for, vault_for
from lp1722_stages import assessment, compact_search, compact_timing, pair_step
import rn1718_run as v3
import sp1710_fresh as frozen
import sp1710_run as history
from ft1578_runtime import GIB, ROOT, awake, free_disk, pin, read, verify, write
from lp1722_pair import row_details

RULE = dict(minimum_plants=3, minimum_correct=1007, total_letters=1027,
            legal_ciphertext_equivalence=True, exact_reencryptions=9,
            every_residual_certified=True, no_shuffle_keys=True, full_shuffle_budget=True)
GENERATION_CAP = 180
SEALED_GENERATION_CAP = 240
CLOSE_CAP = 180
MATE = ("en0", "fi0")


def publish(message, paths):
    v2.hard_end = run.hard_end
    return v2.publish(message, paths)


def confirm(commit, filename):
    v2.hard_end = run.hard_end
    v2.match_commit(commit, run.OUT / filename)
    v2.git("merge-base", "--is-ancestor", commit, "refs/remotes/origin/main")


def tags(mode, rung):
    return [tag_for(mode, rung, label) for label in labels_for(mode)]


def draw(mode, rung, end):
    path = run.WORK / f"{mode}-{rung}-intake.json"
    existing = read(path)
    if existing is not None:
        return existing, None
    result = run.launch("lp1722_worker.py", ("generate", mode, rung, path),
                        f"{mode}-{rung}-generation",
                        SEALED_GENERATION_CAP if mode == "sealed" else GENERATION_CAP, end)
    assert history.good(result), (result, (ROOT / result["log"]["path"]).read_text())
    intake = read(path)
    assert intake["supplied"] == rung and intake["fresh_text_checked"]
    assert set(intake["commitments"]) == set(tags(mode, rung))
    return intake, compact_timing(result)


def valid_steps(selection, caps, pipeline):
    from hf1715_rerank import CAP
    from rn1718_names import NAME_CAP
    from lp1722_pair import PAIR_CAP

    assert selection["complete"] and selection["proposal"]
    per_step = [("handoff", CAP), ("name_step", NAME_CAP)]
    if pipeline == "v4":
        per_step.append(("pair_step", PAIR_CAP))
    for name, limit in per_step:
        row = selection[name]
        if "timing" in row:
            assert row["timing"]["cap_awake_seconds"] == limit, (name, row)
        assert row["status"] != "ERROR", (name, row)
    for row in selection["scores"]:
        timing = row["timing"]
        assert timing["cap_awake_seconds"] == caps["proposal"], timing
        assert timing["returncode"] == 0 or timing["watchdog"] == "time", timing


def solve(intake, mode, rung, pipeline, end):
    caps = run.bind()
    pairs = {tag: run.pair_of(spec) for tag, spec in intake["inputs"].items()}
    current = run.WORK / f"{mode}-{rung}-solver-progress.json"
    cases = read(current) or {}
    for tag in tags(mode, rung):
        pair = pairs[tag]
        case = cases.setdefault(tag, {})
        if "selection" not in case:
            selected = frozen.select(tag, pair, end)
            assert selected["complete"] and selected["proposal"]
            selected = v2.handoff(tag, pair, selected, end)
            selected = v3.rename(tag, pair, selected, end)
            if pipeline == "v4":
                selected = pair_step(tag, pair, selected, end)
            valid_steps(selected, caps, pipeline)
            case["selection"] = selected
            write(current, cases)
        if "primary" not in case:
            primary = frozen.primary(tag, pair, case["selection"], end)
            assert primary["timing"]["cap_awake_seconds"] == caps["engine"], primary
            case["primary"] = primary
            write(current, cases)
    for label in MATE:
        tag = tag_for(mode, rung, label)
        if tag+"-shuffle" not in cases:
            cases[tag+"-shuffle"] = v2.matched_shuffle(tag, pairs, cases[tag]["selection"],
                                                      caps["shuffle"], end)
            write(current, cases)
    for tag in tags(mode, rung):
        case = cases[tag]
        if "repair" not in case and case["primary"]["status"] in ("TIME_CAP", "ERROR"):
            first = run.file_of(case["selection"]["first"])
            row = history.run_proof(tag, "repair", tag + ".repair", caps["repair"], end,
                                    pair=pairs[tag], first=first)
            assert row["timing"]["cap_awake_seconds"] == caps["repair"], row
            case["repair"] = row
            write(current, cases)
    assert set(cases) == set(intake["inputs"])
    return cases


def compact_decisions(cases):
    compact = {}
    for tag, row in cases.items():
        if tag.endswith("-shuffle"):
            compact[tag] = compact_search(row)
            continue
        selected = row["selection"]
        steps = {name: {k: v for k, v in selected[name].items() if k != "starts"}
                 for name in ("handoff", "name_step", "pair_step") if name in selected}
        scores = [{k: v for k, v in score.items() if k != "timing"} |
                  dict(timing=compact_timing(score["timing"])) for score in selected["scores"]]
        compact[tag] = dict(selection={k: selected[k] for k in
                                        ("proposal", "first", "index", "prefix_hits", "complete")}
                            | steps | dict(scores=scores),
                            primary=compact_search(row["primary"]), repair=compact_search(row.get("repair")))
    return compact


def evaluate(intake, cases, mode, rung):
    plants, shuffles = {}, {}
    for tag in tags(mode, rung):
        pair = run.pair_of(intake["inputs"][tag])
        answer = run.file_of(intake["commitments"][tag])
        selected = cases[tag]["selection"]
        result = assessment(cases[tag], pair, answer)
        result["proposal_hits"] = selected["prefix_hits"]
        if mode == "opened":
            from ss1686_moves import prefix_hits

            packet, truth, guess = read(pair[0]), read(answer), read(run.file_of(selected["proposal"]))
            details = row_details(packet, truth, guess)
            details["name_oracle_hits"] = prefix_hits(packet, dict(T=guess["T"], q=truth["q"]))
            details["row_oracle_hits"] = prefix_hits(packet, dict(T=truth["T"], q=guess["q"]))
            details["both_oracle_hits"] = prefix_hits(packet, truth)
            assert details["both_oracle_hits"] == rung and details["supplied_hits"] == result["proposal_hits"]
            result["diagnosis"] = details
        plants[tag] = result
    for tag, row in cases.items():
        if tag.endswith("-shuffle"):
            shuffles[tag] = compact_search(row)
    counts = Counter(x["status"] for x in shuffles.values())
    assert set(counts) <= {"TIME_CAP", "PROVED_KEYLESS", "LEGAL_KEY"} and sum(counts.values()) == 2
    return dict(plants=plants, shuffles=shuffles,
                qualifying=sum(row["qualifying"] for row in plants.values()),
                exhausted_shuffles=counts["PROVED_KEYLESS"], capped_shuffles=counts["TIME_CAP"],
                legal_shuffles=counts["LEGAL_KEY"])


def proposal_forecast(development, opened_receipt=None):
    base = development["forecast"]
    plant = (base["panel_awake_seconds"]-2*base["per_shuffle_awake_seconds"])/4
    if opened_receipt is not None:
        # Use the greater of the previous prediction and the slower opened plant's
        # whole-pipeline awake cost with 15% margin.
        decisions = read(run.OUT / f"OPENED_{opened_receipt['rung']}_DECISIONS.json")["cases"]
        for tag, row in decisions.items():
            if tag.endswith("-shuffle"):
                continue
            selected = row["selection"]
            steps = [selected.get(k, {}).get("timing") for k in ("handoff", "name_step", "pair_step")]
            steps.extend([row[k].get("timing") for k in ("primary", "repair")])
            steps.extend(attempt["timing"] for attempt in selected["scores"])
            cost = sum(step["awake_seconds"] for step in steps if step)
            plant = max(plant, cost*1.15)
    null = base["per_shuffle_awake_seconds"]
    return dict(per_plant_awake_seconds=round(plant, 3), per_shuffle_awake_seconds=null,
                opened_awake_seconds=round(plant*2+null*2+GENERATION_CAP, 3),
                panel_awake_seconds=round(plant*4+null*2, 3))


def opened_rung(rung, pipeline, end):
    free_disk()
    run.checkpoint(f"OPENED_{rung}_START", status="RUNNING", version=pipeline, cuts=cuts_for(rung))
    intake, generation = draw("opened", rung, end)
    run.checkpoint(f"OPENED_{rung}_INPUTS", status="OPENED_DEVELOPMENT_INPUTS",
                   intake=pin(run.WORK / f"opened-{rung}-intake.json"), generation=generation, **intake)
    cases = solve(intake, "opened", rung, pipeline, end)
    run.checkpoint(f"OPENED_{rung}_DECISIONS", status="COMPLETE",
                   version=pipeline, cases=compact_decisions(cases))
    grades = evaluate(intake, cases, "opened", rung)
    assert awake() < end
    return run.checkpoint(f"OPENED_{rung}", status="READ" if grades["qualifying"] == 2 and
                          not grades["legal_shuffles"] else "MISS", rung=rung,
                          version=pipeline, **grades)


def opened():
    development = read(run.OUT / "STAGE1.json")
    assert development["status"] in ("RETAIN_V3", "FROZEN_V4")
    pipeline = development["version"]
    end = run.begin(2, 4500)
    grades = read(run.OUT / "OPENED_899.json") or opened_rung(899, pipeline, end)
    forecast = proposal_forecast(development, grades)
    if grades["status"] != "READ":
        return run.checkpoint("STAGE2", status="MISS_AT_899", lowest_rung=None,
                              opened_899=pin(run.OUT / "OPENED_899.json"), forecast=forecast,
                              optional_840="UNRUN_899_FAILED")
    optional = "UNRUN_TIME_LIMIT"
    lowest = 899
    if (forecast["opened_awake_seconds"] <= end-awake() and
        forecast["opened_awake_seconds"]+forecast["panel_awake_seconds"]+run.RESERVE <= run.hard_end()-awake()):
        lower = opened_rung(840, pipeline, end)
        optional = lower["status"]
        if optional == "READ":
            lowest = 840
            forecast = proposal_forecast(development, lower)
    run.checkpoint("STAGE2", status="READ", lowest_rung=lowest, version=pipeline,
                   opened_899=pin(run.OUT / "OPENED_899.json"), optional_840=optional,
                   opened_840=pin(run.OUT / "OPENED_840.json") if optional in ("READ", "MISS") else None,
                   forecast=forecast)


@contextmanager
def close_answers(rung, commitments):
    vault = vault_for("sealed", rung)
    corpora = run.WORK / f"sealed-{rung}-corpora"
    blocked = (vault, corpora)
    assert vault.stat().st_mode & 0o777 == 0
    for entry in commitments.values():
        try:
            with (ROOT / entry["path"]).open("rb"):
                raise RuntimeError("Sealed evaluator answer is accessible")
        except PermissionError:
            pass
    previous = os.environ.get("LP1722_CLOSED_ANSWERS")
    os.environ["LP1722_CLOSED_ANSWERS"] = os.pathsep.join(map(str, blocked))
    active = True

    def boundary(event, args):
        if active and event == "open" and isinstance(args[0], (str, bytes, Path)):
            candidate = Path(os.path.abspath(os.fsdecode(args[0])))
            if any(candidate.is_relative_to(path) for path in blocked):
                raise PermissionError("Answer material is sealed during solver execution")

    sys.addaudithook(boundary)
    try:
        yield
    finally:
        active = False
        if previous is None:
            os.environ.pop("LP1722_CLOSED_ANSWERS", None)
        else:
            os.environ["LP1722_CLOSED_ANSWERS"] = previous


def measured_panel_forecast(rung, pipeline):
    # The opened rung supplies current timings, and the previous sealed four
    # plants supply a second timing sample under the same active hardware.
    inherited = read(run.V3 / "SEALED_DECISIONS.json")["cases"]
    opened = read(run.OUT / f"OPENED_{rung}_DECISIONS.json")["cases"]
    maxima = dict(en=0.0, fi=0.0)
    for tag, case in (inherited | opened).items():
        if tag.endswith("-shuffle"):
            continue
        selected = case["selection"]
        timings = [attempt["timing"] for attempt in selected["scores"]]
        timings.extend(selected.get(k, {}).get("timing") for k in ("handoff", "name_step", "pair_step"))
        timings.extend(case.get(k, {}).get("timing") for k in ("primary", "repair"))
        elapsed = sum(row["awake_seconds"] for row in timings if row)
        lang = "en" if "-en" in tag else "fi"
        maxima[lang] = max(elapsed, maxima[lang])
    caps = read(run.BASE / "FREEZE.json")["caps"]
    overhead = 0.05
    per_plant = {lang: int(seconds*(1+overhead) + (65 if pipeline == "v4" else 0) + 1)
                 for lang, seconds in maxima.items()}
    return dict(previous_and_opened_maxima=maxima, per_plant_awake_seconds=per_plant,
                margin=overhead, per_shuffle_awake_seconds=caps["shuffle"],
                panel_awake_seconds=2*sum(per_plant.values())+2*caps["shuffle"])


def stage3():
    prior = read(run.OUT / "STAGE2.json")
    if prior["status"] != "READ":
        return run.checkpoint("STAGE3", status="UNRUN_899_FAILED", blocked_by=prior["status"])
    rung, pipeline = prior["lowest_rung"], prior["version"]
    end = run.begin(3, run.HARD)
    model = measured_panel_forecast(rung, pipeline)
    forecast = model["panel_awake_seconds"]
    available = end-awake()
    if available < forecast+run.RESERVE:
        return run.checkpoint("STAGE3", status="UNRUN_TIME_LIMIT", rung=rung,
                              available_awake_seconds=available, forecast=forecast, forecast_detail=model,
                              reserve_awake_seconds=run.RESERVE)
    inherited = v2.verify_baseline()
    code = [pin(path) for path in sorted((ROOT / "scripts").glob("lp1722_*"))]
    plan = run.checkpoint("PREREGISTRATION", status="FROZEN_BEFORE_GENERATION", rung=rung,
                          cuts=cuts_for(rung), cards=57, version=pipeline,
                          pipeline=pin(run.V3 / "PREREGISTRATION.json"),
                          development=pin(run.OUT / "STAGE1.json"), ladder=pin(run.OUT / "STAGE2.json"),
                          code=code, native=[pin(run.TMP / f"lp1722_{k}.dylib") for k in ("pair", "memory")],
                          caps=inherited["caps"], pattern=tags("sealed", rung),
                          nulls=[tag_for("sealed", rung, label)+"-shuffle" for label in MATE],
                          pass_rule=RULE, worker_count=1, memory_bytes=5*GIB, forecast=forecast, forecast_detail=model,
                          reserve_awake_seconds=run.RESERVE,
                          source="Distinct local editions within the panel, OS-entropy seeds and fresh normalized "
                                 "text fingerprints, with source offsets screened for reused editions and the 1712 generator.",
                          seal="Publish packet and root hashes and answer commitments before solving. "
                               "Lock evaluator and corpus paths during the solve. Publish decisions before grading.")
    receipts = [p for p in sorted(run.OUT.glob("*.json")) if p.name not in
                {"STAGE3.json", "PREREGISTRATION_PUSH.json"}]
    pre = publish(f"Preregister step 1722 sealed {rung}-letter practice", [run.WORK / ".gitignore",
                  *(ROOT / row["path"] for row in plan["code"]), *receipts])
    run.checkpoint("PREREGISTRATION_PUSH", status="PUSHED", commit=pre)
    confirm(pre, "PREREGISTRATION.json")
    if end-awake() < forecast+run.RESERVE-SEALED_GENERATION_CAP:
        return run.checkpoint("STAGE3", status="UNRUN_TIME_LIMIT", rung=rung,
                              phase="before generation", forecast=forecast, preregistration_commit=pre)
    intake, generation = draw("sealed", rung, end)
    run.checkpoint("SEALED_INPUTS", status="SEALED_BEFORE_SOLVE", **intake, generation=generation,
                   preregistration_commit=pre, local_intake=pin(run.WORK / f"sealed-{rung}-intake.json"))
    input_commit = publish("Seal step 1722 fresh plant and shuffle input hashes",
                           [run.OUT / f"{name}.json" for name in ("PREREGISTRATION_PUSH", "SEALED_INPUTS")])
    run.checkpoint("INPUTS_PUSH", status="PUSHED", commit=input_commit)
    confirm(input_commit, "SEALED_INPUTS.json")
    if end-awake() < forecast+run.RESERVE-SEALED_GENERATION_CAP:
        return run.checkpoint("STAGE3", status="UNRUN_TIME_LIMIT", rung=rung,
                              phase="before solving", forecast=forecast, input_commit=input_commit)
    for spec in (*plan["code"], *plan["native"]):
        verify(spec)
    with close_answers(rung, intake["commitments"]):
        cases = solve(intake, "sealed", rung, pipeline, end-CLOSE_CAP)
        decisions = compact_decisions(cases)
        run.checkpoint("SEALED_DECISIONS", status="COMPLETE_BEFORE_ANSWERS",
                       cases=decisions, version=pipeline, rung=rung, input_commit=input_commit,
                       preregistration_commit=pre)
        decision_commit = publish("Seal step 1722 puzzle decisions before grading",
                                  [run.OUT / f"{name}.json" for name in ("INPUTS_PUSH", "SEALED_DECISIONS")])
        run.checkpoint("DECISIONS_PUSH", status="PUSHED", commit=decision_commit)
        confirm(decision_commit, "SEALED_DECISIONS.json")
    vault_for("sealed", rung).chmod(0o700)
    grades = evaluate(read(run.OUT / "SEALED_INPUTS.json"), read(run.OUT / "SEALED_DECISIONS.json")["cases"],
                      "sealed", rung)
    run.checkpoint("STAGE3", status="PASS_PRACTICE" if grades["qualifying"] >= RULE["minimum_plants"] and
                   not grades["legal_shuffles"] else "DID_NOT_PASS",
                   rung=rung, version=pipeline, decision_commit=decision_commit,
                   preregistration_commit=pre, input_commit=input_commit, **grades)
