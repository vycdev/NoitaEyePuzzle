"""Select proposals, run the unchanged whole-text search and grade practice reads."""

from collections import Counter
from functools import partial
import math
import os
import shutil

from ft1578_runtime import ROOT, awake, pin, read, verify, write
from ms1705_protocol import (LANE3, MIN_CORRECT, MIN_SEALED_LEFT, PLANT_CAP, PROPOSAL_CAP,
                             SCHEDULE, SHUFFLE_CAP, commit_push, freeze, verify_protocol)
from ms1705_run import (BASELINE, LABELS, OUT, WORK, Job, answer, boundary,
                        checkpoint, good, opened, remaining, supervise)


def proposal_input(packet, root):
    from ss1686_moves import adapter

    data = read(packet)
    p = adapter(data)
    return p, data["names"], data["sites"], pin(root)["sha256"]


def selected_path(tag):
    return WORK / "selected" / f"{tag}.json"


def candidate_path(tag, index):
    return WORK / "starts" / tag / f"{index:02d}.json"


def choose(tag, packet, origin, specs, timings):
    from ss1686_moves import prefix_hits

    data, scores, best, selected = read(packet), [], None, None
    for index, spec in enumerate(specs):
        timing = timings[f"proposal-{origin}-{index:02d}"]
        row = dict(index=index, method=spec["method"], seed=spec["seed"],
                   status="COMPLETE" if good(timing) else "INCOMPLETE")
        if good(timing):
            guess = read(candidate_path(origin, index))
            hits = prefix_hits(data, guess)
            assert hits == guess["prefix_hits"]
            loss = guess["stats"]["best_surrogate_loss"]
            rank = (-hits, loss, index)
            row.update(hits=hits, loss=loss, iterations=guess["stats"]["iterations"],
                       reassigned_names=guess["names_reassigned"],
                       rounded_name_hits=guess["rounded_name_hits"])
            if best is None or rank < best:
                best, selected = rank, guess
        scores.append(row)
    summary = dict(tag=tag, shared_proposals_from=origin, scores=scores,
                   n_complete=sum(s["status"] == "COMPLETE" for s in scores),
                   selected=None, selected_start=None, spread=None, best_hits=None)
    if best is not None:
        hits = [row["hits"] for row in scores if "hits" in row]
        output = selected_path(tag)
        write(output, selected)
        summary.update(selected=pin(output), selected_start=best[2], spread=[min(hits), max(hits)],
                       best_hits=-best[0])
    return summary


def propose(cases, specs, end):
    fingerprints, origins, jobs = {}, {}, []
    for tag, (packet, root) in cases.items():
        signature = proposal_input(packet, root)
        origin = next((name for name, prior in fingerprints.items() if prior == signature), tag)
        origins[tag] = origin
        if origin != tag:
            continue
        fingerprints[tag] = signature
        (WORK / "starts" / tag).mkdir(exist_ok=True)
        for index, _ in enumerate(specs):
            path = candidate_path(tag, index)
            jobs.append(Job(f"proposal-{tag}-{index:02d}", PROPOSAL_CAP,
                            ("start", packet, root, SCHEDULE, path, index)))
    timings = supervise(jobs, end)
    decisions = {tag: choose(tag, packet, origins[tag], specs, timings)
                 for tag, (packet, _) in cases.items()}
    return decisions, timings


def grade_starts(selection, opened_cases):
    from scipy.stats import spearmanr
    from ss1686_moves import used_rows

    for tag, summary in selection.items():
        if tag.endswith("-shuffle"):
            continue
        truth = read(answer(tag))
        rows = sorted(used_rows(read(opened_cases[tag][0])))
        complete = [score for score in summary["scores"] if score["status"] == "COMPLETE"]
        origin = summary["shared_proposals_from"]
        for row in complete:
            key = read(candidate_path(origin, row["index"]))
            row["correct_reset"] = sum(x == y for x, y in zip(key["q"], truth["q"], strict=True))
            row["correct_used_rows"] = sum(key["T"][x] == truth["T"][x] for x in rows)
            row["correct_total"] = row["correct_reset"] + row["correct_used_rows"]
        summary["used_rows"] = len(rows)
        summary["replay_correctness_spearman"] = {}
        hits = [row["hits"] for row in complete]
        for metric in ("correct_reset", "correct_used_rows", "correct_total"):
            values = [row[metric] for row in complete]
            rho = spearmanr(hits, values).statistic if len(set(hits)) > 1 and len(set(values)) > 1 else None
            summary["replay_correctness_spearman"][metric] = (
                float(rho) if rho is not None and math.isfinite(rho) else None)


def stage2():
    oracle = read(OUT / "STAGE1.json")
    assert oracle["pinned_reset"] and oracle["admission"]["status"] in {"REPLAY", "UNSAT", "TIME_CAP"}
    end = boundary("STAGE2")
    audit = WORK / "baseline/frozen-path-tiny.json"
    assert read(audit)["status"] == "PASS"
    checkpoint("FINAL_PATH_AUDIT", status="PASS", audit=read(audit))
    revision = freeze()
    checkpoint("FREEZE_PUSH", status="PUSHED", commit=revision, protocol=pin(SCHEDULE))
    config = verify_protocol()
    order = ("EN-76681", "LJ-EN", "FI-1665")
    cases = {label + ("-shuffle" if shuffle else ""): opened(label, shuffle)
             for label in order for shuffle in (False, True)}
    choices, timings = propose(cases, config["starts"], end - 45)
    checkpoint("PILOT_SELECTION", status="SELECTED_BEFORE_KEY_GRADING", selections=choices,
               freeze_commit=revision, timings=timings)
    grade_starts(choices, cases)
    thresholds = BASELINE | {"EN-76681": 600}
    thresholds = {label: value - (0 if label == "EN-76681" else 20)
                  for label, value in thresholds.items()}
    passed = all(choice["n_complete"] == len(config["starts"]) for choice in choices.values()) and all(
        choices[label]["best_hits"] >= threshold for label, threshold in thresholds.items())
    checkpoint("STAGE2", status="PASS" if passed else "PILOT_FAILED", thresholds=thresholds,
               selections=choices, timings=timings, selected_before_grading=pin(OUT / "PILOT_SELECTION.json"))
    return passed


def core_args(packet, root, proposal, output, nominal, end, invoked):
    return ("core", packet, root, proposal, output, invoked,
            min(nominal, end - invoked), os.getpid())


def summarize(packet, output, timing, nominal):
    from nj1606_common import replay
    from sc1409_replay_io import text_hash

    raw = read(output) or {}
    status = raw.get("status") if good(timing) else None
    if status == "TIME_CAP" and timing["cap_awake_seconds"] < nominal - .5:
        status = "STAGE_TIME_CAP"
    if status is None:
        if timing["watchdog"] == "time":
            status = "WATCHDOG_CAP"
        elif timing["watchdog"] == "stage_deadline":
            status = "NOT_RUN_TIME_LIMIT"
        else:
            status = "ERROR"
    summary = dict(status=status, timing=timing, search_budget_s=nominal,
                   raw=pin(output) if raw else None, search_elapsed_s=raw.get("elapsed"),
                   final_cuts=raw.get("cutoffs"), sat=raw.get("sat"),
                   complete_rounds=len(raw.get("rounds", [])),
                   prefix_hits=raw.get("prefix_hits"))
    if status == "REPLAY":
        key = raw["certificate"]["witness"]
        summary.update(physical=replay(read(packet), key, "L1249"),
                       first_replay_s=raw["certificate"]["seconds"],
                       text_sha256=text_hash(key["plaintext"]))
    return summary


def run_panel(cases, selections, end, panel):
    jobs, decisions = [], {}
    directory = WORK / "search"
    for tag, (packet, root) in cases.items():
        decision = selections[tag]
        if decision["n_complete"] != len(read(SCHEDULE)["starts"]):
            decisions[tag] = dict(status="PROPOSAL_INCOMPLETE")
            continue
        output = directory / f"{tag}.json"
        proposal = ROOT / verify(decision["selected"])["path"]
        nominal = SHUFFLE_CAP if tag.endswith("-shuffle") else PLANT_CAP
        args = partial(core_args, packet, root, proposal, output, nominal, end)
        jobs.append(Job(f"search-{tag}", nominal, args, "he1699_engine.py"))
    reports = supervise(jobs, end)
    for name, timing in reports.items():
        tag = name.removeprefix("search-")
        nominal = SHUFFLE_CAP if tag.endswith("-shuffle") else PLANT_CAP
        decisions[tag] = summarize(cases[tag][0], directory / f"{tag}.json", timing, nominal)
    checkpoint(f"{panel}_DECISIONS", status="SEALED_BEFORE_GRADING",
               cases=decisions, protocol=pin(SCHEDULE))
    return decisions


def grades(cases, answers, decisions):
    from nj1606_common import grade

    for tag, decision in decisions.items():
        decision["read"] = False
        if tag not in answers or decision["status"] != "REPLAY":
            continue
        key = read(ROOT / verify(decision["raw"])["path"])["certificate"]["witness"]
        score = grade(read(cases[tag][0]), read(answers[tag]), key, "L1249")
        decision["grade"] = {field: score[field] for field in
                             ("correct", "total", "hidden_correct", "hidden", "ciphertext_equivalent",
                              "residuals", "text_sha256", "exact_reset_names", "exact_move_rows")}
        decision["read"] = score["correct"] >= MIN_CORRECT and score["ciphertext_equivalent"]
    controls = dict(Counter(row["status"] for tag, row in decisions.items() if tag.endswith("-shuffle")))
    return sum(decision["read"] for decision in decisions.values()), controls


def stage3():
    end = boundary("STAGE3")
    pilot = read(OUT / "STAGE2.json")
    assert pilot["status"] == "PASS"
    verify_protocol()
    # Start the hard English plant no later than the two archived positive controls.
    order = ("EN-76681", "FI-1665", "LJ-EN")
    cases = {label: opened(label) for label in order}
    cases.update({label + "-shuffle": opened(label, True) for label in order})
    decisions = run_panel(cases, pilot["selections"], end - 30, "OPENED")
    count, controls = grades(cases, {label: answer(label) for label in LABELS}, decisions)
    passes = count == 3 and sum(controls.get(x, 0) for x in
                                ("UNSAT", "BASE_ROOT_UNSAT", "TIME_CAP")) == 3
    checkpoint("STAGE3", status="PASS" if passes else "DID_NOT_PASS", reads=count,
               shuffles=controls, cases=decisions, decisions=pin(OUT / "OPENED_DECISIONS.json"))
    return passes


def stage4():
    assert read(OUT / "STAGE3.json")["status"] == "PASS"
    if remaining() < MIN_SEALED_LEFT:
        checkpoint("STAGE4", status="UNOPENED_TIME_LIMIT", minimum_awake_s=MIN_SEALED_LEFT)
        return
    end = boundary("STAGE4") - 90
    config = verify_protocol()
    receipt = LANE3 / "results/prefixrepair43_1695_20261123/SEALED43_INPUTS.json"
    if not receipt.is_file():
        checkpoint("STAGE4", status="BLOCKED_MISSING_MANIFEST", expected=str(receipt))
        return
    archive = read(receipt)
    assert archive["cards"] == 43 and archive["supplied"] == 960
    labels = ("43-en0-960", "43-en1-960", "43-fi0-960", "43-fi1-960")
    assert set(archive["answer_commitments"]) == set(labels)
    tags = [*labels, *(label + "-shuffle" for label in labels)]
    assert set(archive["inputs"]) == set(tags)
    cases, paths = {}, {}
    source_directory = LANE3 / "generated/prefixrepair43_1695/solver/inputs"
    missing = [str(path) for tag in tags for field in ("packet", "root")
               if not (path := source_directory / f"{tag}.{field}.json").is_file()]
    if missing:
        checkpoint("STAGE4", status="BLOCKED_MISSING_SEALED_INPUTS", expected=missing)
        return
    for tag in tags:
        cases[tag] = []
        paths[tag] = {}
        for field in ("packet", "root"):
            spec = archive["inputs"][tag][field]
            source = source_directory / f"{tag}.{field}.json"
            verify(spec, source)
            target = WORK / "inputs" / source.name
            shutil.copyfile(source, target)
            paths[tag][field] = verify(spec, target)
            cases[tag].append(target)
    checkpoint("SEALED_INPUTS", status="COPIED_AND_HASHED_WITHOUT_ANSWERS",
               upstream=pin(receipt), inputs=paths, answer_commitments=archive["answer_commitments"])
    input_commit = commit_push([OUT / "SEALED_INPUTS.json", OUT / "STAGE4_START.json"],
                               "Pin four sealed 43-card practice puzzles and shuffles")
    selected, timings = propose(cases, config["starts"], end)
    checkpoint("SEALED_SELECTION", status="SELECTED_BEFORE_GRADING", inputs_commit=input_commit,
               selections=selected, timings=timings)
    decisions = run_panel(cases, selected, end, "SEALED")
    decision_commit = commit_push([OUT / "SEALED_SELECTION.json", OUT / "SEALED_DECISIONS.json"],
                                  "Seal blind practice puzzle decisions before grading")
    answers = {}
    for tag in labels:
        path = LANE3 / "generated/prefixrepair43_1695/evaluator" / f"{tag}.answer.json"
        if not path.is_file():
            checkpoint("STAGE4", status="BLOCKED_MISSING_EVALUATOR_FILE", expected=str(path),
                       decision_commit=decision_commit)
            return
        verify(archive["answer_commitments"][tag], path)
        answers[tag] = path
    count, controls = grades(cases, answers, decisions)
    passes = count >= 3 and sum(controls.get(x, 0) for x in ("UNSAT", "BASE_ROOT_UNSAT")) == 4
    checkpoint("STAGE4", status="PASS" if passes else "DID_NOT_PASS", reads=count,
               shuffles=controls, cases=decisions, input_commit=input_commit,
               decision_commit=decision_commit)


def optional():
    if remaining() < 1200:
        checkpoint("OPTIONAL", status="SKIPPED_TIME_LIMIT")
        return
    end = boundary("OPTIONAL")
    source = LANE3 / "generated/wholetextlong_1700/inputs/inputs"
    source_files = [source / name for name in ("57-en-full.json", "57-en-full.root.json")]
    if not all(path.is_file() for path in source_files):
        checkpoint("OPTIONAL", status="BLOCKED_MISSING_INPUT", expected=list(map(str, source_files)))
        return
    local = []
    for path in source_files:
        target = WORK / "inputs" / path.name
        shutil.copyfile(path, target)
        verify(pin(path), target)
        local.append(target)
    assert read(local[0])["n"] == 57
    config = verify_protocol()
    selected, timings = propose({"57-en-full": local}, config["starts"], end - 15)
    choice = selected["57-en-full"]
    checkpoint("OPTIONAL", status="REPORT_ONLY" if choice["n_complete"] == len(config["starts"])
               else "INCOMPLETE_TIME_LIMIT", inputs=list(map(pin, source_files)),
               selection=choice, timings=timings)
