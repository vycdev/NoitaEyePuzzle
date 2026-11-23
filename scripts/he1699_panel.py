"""Freeze inputs, then run and grade the whole-message and eight-pin arms."""

import os
from pathlib import Path
import subprocess
import sys

from he1699_run import (ASSETS, CLOSEOUT, CORE_CAP, GIB, LABELS, MIN_CORRECT, MIN_SEALED_LEFT,
                        OLD1691, OLD1694, OUT, P8_CAP, PROPOSAL_CAP, ROOT, RUNGS, SHUFFLE_CAP,
                        SOURCE, STOCK, WORK, Job, answer_path, awake, boundary, committed, hard_end,
                        pin, read, required, seal, stamp, supervise, target, verify, write)

FREEZE = OUT / "FREEZE.json"


def freeze():
    import numpy
    import pysolvers
    import scipy
    from he1699_engine import LEVELS
    from wt1694_solver import PIN_COUNT, SMOOTH_ITERATIONS, SMOOTH_SECONDS, SMOOTH_SEED, stock

    stage = read(OUT / "STAGE0.json")
    assert stage["status"] == "PASS"
    remote = subprocess.check_output(["git", "ls-remote", "origin", "refs/heads/main"], text=True).split()[0]
    reviewed = subprocess.check_output(["git", "rev-parse", "origin/main"], text=True).strip()
    if reviewed != remote:
        subprocess.run(["git", "fetch", "origin", "main"], check=True)
        reviewed = subprocess.check_output(["git", "rev-parse", "origin/main"], text=True).strip()
    history = subprocess.check_output(["git", "log", "--format=%h %s", "-100", reviewed], text=True)
    rule = [line for line in history.splitlines() if "1698" in line and
            any(word in line.lower() for word in ("tie", "end", "rank", "equiv"))]
    tree = subprocess.check_output(["git", "ls-tree", "-r", "--name-only", reviewed, "--", "scripts"],
                                   text=True)
    rule.extend(name for name in tree.splitlines() if "1698" in name)
    if rule:
        raise RuntimeError(f"Review the published step 1698 freeze before grading: {rule}")
    # Reuse the published dependency manifests and add the hidden-mode and
    # reference-arm imports whose semantics this run exercises.
    inherited = {spec["path"]: spec for spec in read(OLD1694)["inputs"]["source_code"]
                 + read(OLD1694)["code"] if spec["path"].startswith("scripts/")}
    names = ("lt1696_core.py", "lt1696_sources.py", "lt1696_source_retry.py", "ss1691_packets.py",
             "ss1691_run.py", "ss1686_worker.py", "ss1686_moves.py", "ss1686_round.cpp",
             "sp1665_search.py", "sp1665_checks.py", "cw1656_worker.py", "cw1656_deadline.cpp",
             "nj1606_common.py", "nj1606_prepare.py", "fm1577_common.py", "fm1577_encoding.py",
             "h43_1607_packets.py", "dt1568_prepare.py", "ro1475_sources.py", "gp1581_sources.py",
             "hp1668_sources.py")
    paths = [SOURCE / name for name in names if (SOURCE / name).is_file()]
    paths += list(sorted(SOURCE.glob("he1699_*.py")))
    code = inherited | {spec["path"]: spec for spec in map(pin, paths)}
    assert all((SOURCE / name).is_file() for name in names)
    for spec in code.values():
        verify(spec)
    stamp("FREEZE", status="FROZEN_BEFORE_SEARCH_OR_DIAGNOSTICS", cards=43,
          alphabet=27, family="L1249", readers="floor(43 * letter / 27)",
          framing="Nine reset messages. Read, cyclic advance by one, then identity, three-cycle or two swaps.",
          cuts=stage["cuts"], inputs=stage["inputs"], opened_evaluator=stage["archives"],
          code=code, assets=stage["assets"], baseline_freezes=list(map(pin, (OLD1694, OLD1691, STOCK))),
          python=sys.version.split()[0], numpy=numpy.__version__, scipy=scipy.__version__,
          native_sat=pin(Path(pysolvers.__file__)), sat_seed=stock.SEED,
          budget=dict(proposal_s=PROPOSAL_CAP, core_search_s=CORE_CAP, shuffle_total_s=SHUFFLE_CAP,
                      p8_search_s=P8_CAP, workers=2, threads_per_child=1, rss_limit_bytes=5*GIB,
                      disk_min_bytes=6*GIB, hard_awake_s=12600, closeout_reserve_s=CLOSEOUT,
                      sealed_run_min_left_s=MIN_SEALED_LEFT),
          core=dict(formula="1694 stock E+P, exact hidden-letter variables and compact suffix transport",
                    levels=LEVELS, ranked_by="1694 native L1249 ranked menu with 128 retained per row",
                    pin_count=PIN_COUNT, pin_order="Most frequent supplied variable letters, then numeric ID",
                    widening="One rung only for cuts in a failed assumption core. Drop only core pins.",
                    proposal=dict(seconds=SMOOTH_SECONDS, iterations=SMOOTH_ITERATIONS,
                                  seeds=list(range(SMOOTH_SEED, SMOOTH_SEED + 3)),
                                  data="Paired supplied prefixes. Reuse proposal for identical plant/shuffle prefixes."),
                    candidates="First complete legal replay. No search after the first replay."),
          p8=dict(source="1691 43-card smoother and native rank/round, then unchanged eight-pin finisher",
                  smoothing_reserve_s=12, reference_only=True),
          rule=dict(min_correct=MIN_CORRECT, total=1027, opened="3/3 CORE plant reads and zero CORE shuffle keys",
                    sealed="3/4 CORE plant reads and zero CORE shuffle keys. Record caps as unresolved.",
                    incomplete="Errors and non-runs are neither keyless controls nor full-budget caps.",
                    acceptance="All supplied letters and all nine re-encryptions, threshold and exact equivalence.",
                    grading="Raw first replay. No published and frozen 1698 equivalent-ending selection found.",
                    checked_origin=reviewed),
          schedule=dict(opened="All three plants and shuffles for both arms. Then 999 and 1027 for each failed plant.",
                        rungs="Report only; same proposal and search ceilings. No rung shuffles searched.",
                        sealed="Fresh 2+2, four shuffles, commit input and answer hashes before search and "
                               "decision hashes before opening answers. If below 100 minutes, keep unopened."),
          regenerate="python -B scripts/he1699_run.py stage0; python -B scripts/he1699_run.py run")
    owned = [path for path in paths if path.name.startswith("he1699_")]
    return seal([*owned, WORK / ".gitignore", OUT / "START.json", OUT / "STAGE0_START.json", OUT / "PREFLIGHT_CORRECTION.json",
                 OUT / "STAGE0.json", OUT / "STAGE1_START.json", FREEZE],
                "Freeze 43-card whole-message hidden-letter puzzle panel")


def verify_freeze():
    digest = committed(FREEZE)
    config = read(FREEZE)
    for spec in (*config["code"].values(), *config["assets"].values(), *config["baseline_freezes"],
                 config["native_sat"]):
        verify(spec)
    for row in config["inputs"].values():
        for field in ("packet", "root"):
            verify(row[field])
    return digest, config


def workfile(tag, name):
    directory = WORK / "runs" / tag
    directory.mkdir(exist_ok=True)
    return directory / name


def proposal_file(tag, arm):
    return workfile(tag, f"{arm}.proposal.json")


def proposals(tags, end):
    jobs = [Job(f"proposal-{tag}", PROPOSAL_CAP,
                ("proposal", target(tag)[0], proposal_file(tag, "CORE"))) for tag in tags]
    return {label.removeprefix("proposal-"): timing for label, timing in supervise(jobs, end)}


def diagnostic(end):
    tags = [f"{label}-{count}" for count in RUNGS for label in LABELS]
    timings = proposals(tags, end)
    checks, jobs = {}, []
    for tag, timing in timings.items():
        checks[tag] = dict(proposal=timing)
        if timing["returncode"] == 0 and timing["watchdog"] is None:
            label = tag.rsplit("-", 1)[0]
            path = proposal_file(tag, "CORE")
            checks[tag]["proposal_file"] = pin(path)
            jobs.append(Job(tag, 120, ("diagnostic", target(tag)[0], path, answer_path(label),
                                       workfile(tag, "diagnostic.json"))))
    for tag, timing in supervise(jobs, end):
        required(timing)
        checks[tag].update(report=read(workfile(tag, "diagnostic.json")), rank_timing=timing)
    return checks


def p8_proposals(tags, end):
    from ss1686_moves import frequency, load_native, load_ranks, prefix_hits

    def files(tag):
        return tuple(workfile(tag, f"P8.{suffix}") for suffix in ("soft.txt", "warm.txt", "rank.txt"))

    jobs = [Job(f"p8-smooth-{tag}", PROPOSAL_CAP - 4,
                ("smooth", target(tag)[0], files(tag)[0], PROPOSAL_CAP - 12),
                "ss1686_worker.py") for tag in tags]
    timings = {}
    for label, timing in supervise(jobs, end):
        tag = label.removeprefix("p8-smooth-")
        timings[tag] = dict(smoother=timing)
    for index, mode in enumerate(("round", "rank"), start=1):
        followups = []
        for tag, history in timings.items():
            if len(history) != index or any(row["returncode"] or row["watchdog"] for row in history.values()):
                continue
            allowance = min(25, PROPOSAL_CAP - sum(row["awake_seconds"] for row in history.values()))
            if allowance < 3:
                continue
            soft, warm, ranks = files(tag)
            dest = warm if mode == "round" else ranks
            followups.append(Job(tag + "_" + mode, allowance,
                                 ("exec", ASSETS / "native_round", "--" + mode, soft, dest)))
        for job, timing in supervise(followups, end):
            tag, phase = job.rsplit("_", 1)
            timings[tag][phase] = timing
    for tag, history in timings.items():
        if len(history) != 3 or any(row["returncode"] or row["watchdog"] for row in history.values()):
            continue
        soft, warm, ranks_path = files(tag)
        packet = read(target(tag)[0])
        key = load_native(warm, packet["n"], packet["a"])
        ranks = load_ranks(ranks_path)
        assert [row["top"][0]["row"] for row in ranks] == key["T"]
        write(proposal_file(tag, "P8"), dict(key, ranks=ranks, stats=read(soft.with_suffix(".json")),
                                            frequent=frequency(packet)[0], prefix_hits=prefix_hits(packet, key)))
    return timings


def search_jobs(tags, arm, proposal_timings):
    jobs, outcomes = [], {}
    for tag in tags:
        base = tag.removesuffix("-shuffle")
        proposal = proposal_file(base, arm)
        packet, root = target(tag)
        launch = proposal_timings[base]
        if not proposal.exists():
            outcomes[tag] = dict(status="PROPOSAL_INCOMPLETE")
            continue
        out = workfile(tag, f"{arm}.raw.json")
        cap = SHUFFLE_CAP if tag.endswith("-shuffle") else CORE_CAP if arm == "CORE" else P8_CAP

        def args(started, packet=packet, root=root, proposal=proposal, out=out, cap=cap):
            if arm == "CORE":
                return ("core", packet, root, proposal, out, started, cap, os.getpid())
            return ("finish", packet, root, proposal, ASSETS / "deadline.dylib", STOCK, out,
                    "P", 8, started, cap, os.getpid())

        jobs.append(Job(f"{arm}_{tag}", cap, args,
                        "he1699_engine.py" if arm == "CORE" else "ss1686_worker.py"))
        outcomes[tag] = dict(status="PENDING", nominal_search_cap=cap, shared_proposal=pin(proposal),
                             prefix_hits=read(proposal)["prefix_hits"],
                             proposal_awake=0 if tag.endswith("-shuffle") else
                             launch["awake_seconds"] if arm == "CORE" else
                             sum(item["awake_seconds"] for item in launch.values()))
    return jobs, outcomes


def summarize(tag, arm, timing):
    from nj1606_common import replay
    from sc1409_replay_io import text_hash

    output = workfile(tag, f"{arm}.raw.json")
    row = read(output) or {}
    status = row.get("status")
    if timing["watchdog"] in ("time", "stage_deadline"):
        status = "TIME_CAP" if timing["watchdog"] == "time" else "NOT_RUN_TIME_LIMIT"
    elif timing["returncode"] or timing["watchdog"] or not status:
        status = "ERROR"
    keys = ("elapsed", "build_seconds", "sat", "active_round", "rounds", "cutoffs", "pins_after",
            "initial_pins", "pins", "prefix_models", "suffix_clauses", "prefix_hits", "base_cnf",
            "restricted_cnf")
    summary = {field: row[field] for field in keys if field in row}
    rounds = row.get("rounds", [])
    summary.update(status=status, timing=timing, raw=pin(output) if row else None,
                   rows_widened=sorted({x for r in rounds for x in r.get("rows_widened", [])}),
                   rows_freed=sorted({x for r in rounds for x in r.get("rows_freed", [])}),
                   pins_dropped=sorted({x for r in rounds for x in r.get("pins_dropped", [])}),
                   widening_steps=sum(len(r.get("rows_widened", [])) for r in rounds))
    if status == "REPLAY":
        cert = row["certificate"]
        key = cert["witness"]
        summary.update(physical=replay(read(target(tag)[0]), key, "L1249"),
                       text_sha256=text_hash(key["plaintext"]), first_replay_s=cert["seconds"])
    return summary


def search(tags, arms, proposal_timings, end, label):
    # Round-robin launch order gives both arms early slots without expanding
    # the two-child cap. Matching proposals depend on supplied prefixes only.
    plans = {arm: search_jobs(tags, arm, proposal_timings[arm]) for arm in arms}
    jobs = [job for tag in tags for arm in arms for job in plans[arm][0]
            if job.label == f"{arm}_{tag}"]
    cases = {arm: outcomes for arm, (_, outcomes) in plans.items()}
    for name, timing in supervise(jobs, end):
        arm, tag = name.split("_", 1)
        cases[arm][tag].update(summarize(tag, arm, timing))
        write(WORK / "tmp" / f"{label}.progress.json", cases)
    return cases


def grade_cases(cases, expected_answers):
    from nj1606_common import grade

    for arm, results in cases.items():
        for tag, decision in results.items():
            if tag not in expected_answers or decision["status"] != "REPLAY":
                decision["read"] = False
                continue
            key = read(ROOT / verify(decision["raw"])["path"])["certificate"]["witness"]
            truth = read(ROOT / verify(expected_answers[tag])["path"])
            report = grade(read(target(tag)[0]), truth, key, "L1249")
            decision["grade"] = {field: report[field] for field in
                                 ("correct", "total", "hidden_correct", "hidden", "ciphertext_equivalent",
                                  "residuals", "text_sha256", "exact_reset_names", "exact_move_rows")}
            decision["read"] = report["correct"] >= MIN_CORRECT and report["ciphertext_equivalent"]
    return cases


def nulls(results, tags):
    return dict(keys=sum(results[tag]["status"] == "REPLAY" for tag in tags),
                exhausted=sum(results[tag]["status"] in {"UNSAT", "BASE_ROOT_UNSAT",
                                                         "RESTRICTED_EXHAUSTED"} for tag in tags),
                capped=sum(results[tag]["status"] == "TIME_CAP" for tag in tags),
                other=sum(results[tag]["status"] not in {"REPLAY", "UNSAT", "BASE_ROOT_UNSAT",
                                                         "RESTRICTED_EXHAUSTED", "TIME_CAP"}
                          for tag in tags))


def opened(config, diagnostics):
    end = boundary("STAGE2")
    plant_tags = [f"{label}-960" for label in LABELS]
    shuffle_tags = [f"{tag}-shuffle" for tag in plant_tags]
    tags = plant_tags + shuffle_tags
    original = p8_proposals(plant_tags, end)
    write(WORK / "tmp" / "p8-proposals.json", original)
    timings = {"P8": original, "CORE": {tag: diagnostics[tag]["proposal"] for tag in plant_tags}}
    cases = search(tags, ("CORE", "P8"), timings, end, "opened")
    answers = {tag: config["opened_evaluator"][label]["answer"]
               for tag, label in zip(plant_tags, LABELS, strict=True)}
    grade_cases(cases, answers)
    counts = {arm: dict(reads=sum(decisions[tag]["read"] for tag in plant_tags),
                        shuffles=nulls(decisions, shuffle_tags)) for arm, decisions in cases.items()}
    verdict = counts["CORE"]
    passed = verdict["reads"] == 3 and not (verdict["shuffles"]["keys"] or verdict["shuffles"]["other"])
    stamp("STAGE2_OPENED", status="PASS" if passed else "DID_NOT_PASS", counts=counts, cases=cases,
          p8_proposals=original)
    failures = [label for tag, label in zip(plant_tags, LABELS, strict=True) if not cases["CORE"][tag]["read"]]
    report_only = {}
    for count in RUNGS[1:]:
        tags = [f"{label}-{count}" for label in failures]
        if not tags:
            continue
        stamp(f"RUNG_{count}_START", status="RUNNING", deadline_awake=end)
        timings = {"CORE": {tag: diagnostics[tag]["proposal"] for tag in tags}}
        tested = search(tags, ("CORE",), timings, end, f"rungs-{count}")
        answers = {tag: config["opened_evaluator"][label]["answer"]
                   for tag, label in zip(tags, failures, strict=True)}
        report_only[count] = grade_cases(tested, answers)["CORE"]
        stamp(f"RUNG_{count}", status="RECORDED", cases=report_only[count])
    stamp("STAGE2", status="PASS" if passed else "DID_NOT_PASS", counts=counts,
          opened=pin(OUT / "STAGE2_OPENED.json"), rungs=[pin(OUT / f"RUNG_{count}.json")
                                                        for count in report_only])
    return passed


def sealed():
    from he1699_sources import build_panel

    remaining = hard_end() - awake()
    end = boundary("STAGE3")
    enough = remaining >= MIN_SEALED_LEFT
    manifest, build_timing = build_panel(end)
    inputs_file = OUT / "SEALED_INPUTS.json"
    input_hash = seal([OUT / "STAGE3_START.json", OUT / "SEALED_SOURCES.json", inputs_file],
                      "Commit fresh 43-card puzzle inputs before search")
    if not enough:
        return stamp("STAGE3", status="SEALED_UNOPENED_TIME_LIMIT", initial_remaining_s=remaining,
                     input_commit=input_hash, build_timing=build_timing)
    plants = list(manifest["answers"])
    shuffle_tags = [f"{tag}-shuffle" for tag in plants]
    tags = [tag for pair in zip(plants, shuffle_tags, strict=True) for tag in pair]
    for row in manifest["inputs"].values():
        verify(row["packet"])
        verify(row["root"])
    timings = {"CORE": proposals(plants, end)}
    cases = search(tags, ("CORE",), timings, end, "sealed")
    decisions_path = OUT / "SEALED_DECISIONS.json"
    stamp("SEALED_DECISIONS", status="SEALED_BEFORE_ANSWERS", input_commit=input_hash, cases=cases,
          proposal_timings=timings)
    decision_hash = seal([decisions_path], "Commit blind 43-card puzzle decisions before grading")
    grades = grade_cases(read(decisions_path)["cases"], manifest["answers"])["CORE"]
    reads = sum(grades[tag]["read"] for tag in plants)
    controls = nulls(grades, shuffle_tags)
    passed = reads >= 3 and not (controls["keys"] or controls["other"])
    return stamp("STAGE3", status="PASS" if passed else "DID_NOT_PASS", correct_reads=reads,
                 shuffles=controls, grades=grades, input_commit=input_hash, decision_commit=decision_hash,
                 build_timing=build_timing, initial_remaining_s=remaining)


def run(mode):
    assert mode == "run"
    if not FREEZE.exists():
        boundary("STAGE1")
        freeze()
    digest, config = verify_freeze()
    if not (OUT / "STAGE1.json").exists():
        result = diagnostic(hard_end() - CLOSEOUT)
        stamp("STAGE1", status="RECORDED", freeze_commit=digest, diagnostics=result)
    else:
        result = read(OUT / "STAGE1.json")["diagnostics"]
    if not (OUT / "STAGE2.json").exists():
        passed = opened(config, result)
    else:
        passed = read(OUT / "STAGE2.json")["status"] == "PASS"
    if passed:
        try:
            sealed()
        except (OSError, ValueError, TimeoutError, RuntimeError) as error:
            stamp("STAGE3", status="BLOCKED", error=repr(error))
            raise
    else:
        stamp("STAGE3", status="GATED_OFF", reason="Opened whole-message engine failed the 3/3 power gate")
