"""Run the bounded whole-text practice benchmark with the archived solvers."""
from collections import deque
from functools import partial
import os
from pathlib import Path
import shutil
import sys
import time

from ft1578_runtime import (Child, ROOT, awake, environment, free_disk, interruptible,
                            pin, read, utc, verify, write)

WORK = ROOT / "generated/wholetext83_1713"
OUT = ROOT / "results/wholetext83_1713_20261124"
LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
OLD = ROOT / "results/sealed57_1709_20261123"
SCHEDULE = ROOT / "results/multistart43_1705_20261123/FREEZE.json"
REPAIR = ROOT / "results/exacthit57_1708_20261123/FREEZE.json"
PLANTS = ("83-fi", "83-en")
REG = "57-en0"
RESERVE = 240
STARTS = 16


def bulk(tag, kind):
    return WORK / f"wt1713_{tag}.{kind}"


def remaining():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def checkpoint(name, **fields):
    row = dict(utc=utc(), remaining_awake_seconds=round(remaining(), 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["remaining_awake_seconds"], flush=True)
    return row


def begin(name, cap, *, start_relative=False):
    free = free_disk()
    now = awake()
    anchor = read(OUT / "START.json")["start_awake"] if start_relative else now
    end = min(now + remaining() - RESERVE, anchor + cap)
    checkpoint(f"{name}_START", status="RUNNING", stage_deadline_awake=end,
               free_disk_bytes=free)
    if end <= now:
        raise TimeoutError(f"{name} awake budget exhausted")
    return end


def supervise(stage, jobs, end, after=None):
    """Reap every owned child and record timings, including deadline stops."""
    pending, live, done = deque(jobs), {}, {}
    timing_path = OUT / f"{stage}_TIMINGS.json"
    assert not timing_path.exists()
    try:
        while live or (pending and awake() < end - 1):
            while pending and len(live) < 2 and awake() < end - 1:
                label, script, params, cap = pending.popleft()
                cap = min(cap, end - awake())
                args = partial(params, cap=cap) if callable(params) else params
                log = bulk(label, "log")
                if log.exists():
                    log = bulk(label, f"{stage.lower()}.log")
                live[label] = Child(script, args, log, cap)
            for label, child in list(live.items()):
                result = child.poll("stage_deadline" if awake() >= end else None)
                if result is None and child.peak_threads > 1:
                    result = child.poll("thread_limit")
                if result is None:
                    continue
                del live[label]
                done[label] = result | {"log": pin(child.log)}
                write(timing_path, done)
                print(label, result["returncode"], result["watchdog"],
                      round(result["awake_seconds"], 3), flush=True)
                if after and awake() < end - 1:
                    pending.extendleft(reversed(after(label, done)))
            if live:
                time.sleep(.5)
    finally:
        for label, child in live.items():
            done[label] = child.poll("interrupted") | {"log": pin(child.log)}
        write(timing_path, done)
    return done


def valid(timing):
    return timing and timing["returncode"] == 0 and timing["watchdog"] is None


def archive():
    dt = read(ROOT / "results/decktext83_1568_20261121/STAGE0.json")["plants"]
    ft = ROOT / "results/fulltextlong_1578_20261122"
    exact = read(REPAIR.with_name("STAGE0.json"))["archive"]["copied"]
    recorded = {}
    paths = {}
    for tag in PLANTS:
        specs = {k: dt[tag]["modes"]["full"]["files"][k] for k in ("packet", "root")}
        specs["answer"] = dt[tag]["answer"]
        found = {k: LANE3 / v["path"] for k, v in specs.items()}
        archived_pin = LANE3 / f"generated/ft1578/pins/{tag}.json"
        result = read(archived_pin)
        assert result == read(ft / "STAGE0.json")["controls"][tag]["result"]
        assert result["status"] == "SAT"
        if tag == "83-fi":
            for k in ("packet", "root"):
                file = f"eh1708_{tag}-full.{k}.json"
                found[k] = LANE3 / "generated/exacthit57_1708" / file
                verify(exact[file], found[k])
                verify(read(ft / "INPUTS.json")["units"][f"{tag}-full"][k], found[k])
        recorded[tag] = dict(inputs={k: verify(specs[k], v) for k, v in found.items()},
                             ft1578_keyed_sat=pin(archived_pin))
        paths[tag] = tuple(found[k] for k in ("packet", "root", "answer"))
    return paths, recorded


def archived_paths():
    inputs = read(OUT / "STAGE0.json")["archives"]
    return {tag: tuple(Path(row["inputs"][key]["path"]) for key in ("packet", "root", "answer"))
            for tag, row in inputs.items()}


def regression():
    data = read(OLD / "SEALED_INPUTS.json")
    specs = [data["inputs"]["en0"][k] for k in ("packet", "root")]
    specs.append(data["evaluator_commitments"]["en0"])
    return tuple(ROOT / verify(spec)["path"] for spec in specs)


def proposal_jobs(tag, case, *, cap):
    script, operation = ("ms1705_worker.py", "start") if tag == REG else (
        "wt1713_worker.py", "proposal")
    return [(f"{tag}-start{index:02d}", script,
             (operation, *case[:2], SCHEDULE, bulk(f"{tag}-start{index:02d}", "json"), index),
             cap) for index in range(STARTS)]


def selected(tag, kind="selected"):
    return bulk(tag, kind + ".json")


def choose(tag, packet, timings, *, kind="selected"):
    from ss1686_moves import prefix_hits

    case = read(packet)
    scores = []
    for index in range(STARTS):
        label = f"{tag}-start{index:02d}"
        if not valid(timings.get(label)):
            continue
        candidate = read(bulk(label, "json"))
        hits = prefix_hits(case, candidate)
        assert hits == candidate["prefix_hits"]
        scores.append(dict(index=index, hits=hits, loss=candidate["stats"]["best_surrogate_loss"],
                           candidate=pin(bulk(label, "json"))))
    if not scores:
        return dict(status="NO_START", scores=[])
    best = min(scores, key=lambda row: (-row["hits"], row["loss"], row["index"]))
    source = bulk(f"{tag}-start{best['index']:02d}", "json")
    dest = selected(tag, kind)
    for suffix in (".json", ".npz"):
        shutil.copyfile(source.with_suffix(suffix), dest.with_suffix(suffix))
    return dict(status="SELECTED" if len(scores) == STARTS else "INCOMPLETE",
                first=scores[0]["hits"] if scores[0]["index"] == 0 else None,
                best=best, scores=scores, proposal=pin(dest), soft=pin(dest.with_suffix(".npz")))


def search_job(tag, case, proposal, engine, budget, *, attempt=""):
    output = bulk(f"{tag}-{engine}{attempt}", "json")
    if engine == "ranked":
        args = (engine, *case[:2], proposal, output)
    else:
        from wt1713_worker import margins

        first = bulk(f"{tag}-exact{attempt}", "first.json")
        config = bulk(f"{tag}-exact{attempt}", "config.json")
        journal = bulk(f"{tag}-exact{attempt}", "cores.jsonl")
        key = read(proposal)
        write(first, dict(guess={k: key[k] for k in ("q", "T")}, margins=margins(proposal, key)))
        write(config, dict(read(REPAIR)["settings"], schedule=[["A", .88 * budget], ["B", budget]]))
        args = (engine, *case[:2], first, config, output, journal)

    def params(started, cap):
        return (*args, started + cap - .35, os.getpid())

    return f"{tag}-{engine}{attempt}", "ws1709_worker.py", params, budget


def decision(tag, engine, case, timing, *, attempt=""):
    from nj1606_common import replay

    path = bulk(f"{tag}-{engine}{attempt}", "json")
    raw = read(path) or {}
    status = raw.get("status")
    if not valid(timing):
        watchdog = (timing or {}).get("watchdog")
        status = {"time": "TIME_CAP", "stage_deadline": "TIME_CAP",
                  "memory": "MEMORY_CAP"}.get(watchdog, "ERROR")
    if status in {"HARD_UNSAT", "UNSAT", "BASE_ROOT_UNSAT"}:
        status = "PROVED_KEYLESS"
    info = {key: raw[key] for key in ("lower_bound", "build_seconds", "sat",
                                     "sizes_tried", "ranked_prefix_hits", "known_cores",
                                     "final_cores", "certificate_seconds") if key in raw}
    row = dict(status=status, engine=engine, timing=timing, **info)
    if status == "CERTIFIED":
        row["physical"] = replay(read(case[0]), raw["certificate"], "L1249")
        row["certificate_seconds"] = raw.get("certificate_seconds", raw["awake_seconds"])
        witness = bulk(tag, "witness.json")
        write(witness, raw["certificate"])
        row["witness"] = pin(witness)
    return row


def stage0(*, resume=False):
    from ws1709_panel import check_code

    end = begin("STAGE0", 1200, start_relative=True)
    paths, pins = archive()
    frozen = check_code()
    old_freeze = read(OLD / "FREEZE.json")
    verify(old_freeze["native"])
    verify(old_freeze["ranker"])
    reg = regression()
    expected = read(OLD / "SEALED_DECISIONS.json")["cases"]["en0"]["selection"]
    jobs = [("known", "wt1713_worker.py",
             ("controls", bulk("known", "json"), *(p for unit in paths.values() for p in unit)), 120)]
    jobs.extend(proposal_jobs(REG, reg, cap=old_freeze["proposals"]["cap_each"]))
    state = {}

    def after(label, timings):
        if label == "known" and not valid(timings[label]):
            raise RuntimeError("83-card known-key or corrupted-row control failed")
        if label.startswith(f"{REG}-start") and all(
                f"{REG}-start{i:02d}" in timings for i in range(STARTS)):
            choice = state["regression_selection"] = choose(REG, reg[0], timings)
            best = {field: choice["best"][field] for field in expected["best"]}
            if choice["status"] != "SELECTED" or best != expected["best"]:
                raise RuntimeError("Frozen 57-card proposal did not reproduce")
            return [search_job(REG, reg, selected(REG), "ranked", old_freeze["limits"]["plant_ranked"])]
        return []

    if resume:
        previous = read(OUT / "STAGE0_TIMINGS.json")
        assert previous and valid(previous.get("known"))
        continuation = after(f"{REG}-start15", previous)
        assert len(continuation) == 1, "The original 16 regression starts must all be recorded"
        timings = supervise("STAGE0_RESUME", continuation, end)
    else:
        timings = supervise("STAGE0", jobs, end, after)
    controls = read(bulk("known", "json"))
    assert controls and controls["status"] == "PASS"
    result = decision(REG, "ranked", reg, timings.get(f"{REG}-ranked"))
    assert result["status"] == "CERTIFIED", result
    from nj1606_common import grade

    g = grade(read(reg[0]), read(reg[2]), read(bulk(REG, "witness.json")), "L1249")
    assert g["correct"] == g["total"] == 1027
    assert awake() < end
    checkpoint("STAGE0", status="PASS", archives=pins, controls=controls, frozen_code=frozen,
               regression=result, regression_correct=g["correct"], **state)


def stage0_resume():
    failure = read(OUT / "STAGE0.json")
    assert failure["error"] == "RuntimeError: Frozen 57-card proposal did not reproduce"
    write(OUT / "REGRESSION_ADAPTER.json", dict(failure, correction=(
        "Compare the archived index, replay count and loss only. The receipt adds a candidate file "
        "pin that the older receipt does not have. Reuse all original starts and the original deadline.")))
    stage0(resume=True)


def oracle(packet, candidate, answer):
    from ss1686_moves import used_rows

    case, actual = read(packet), read(answer)
    used = sorted(used_rows(case) - dict(case["moves"]).keys())
    return dict(wrong_rows=sum(candidate["T"][x] != actual["T"][x] for x in used),
                used_rows=len(used), wrong_names=sum(x != y for x, y in
                    zip(candidate["q"], actual["q"], strict=True)), names=case["n"])


def stage1(*, resume=False):
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    if resume:
        free_disk()
        end = read(OUT / "STAGE1_START.json")["stage_deadline_awake"]
        checkpoint("STAGE1_ADAPTER_RETRY", status="RETRYING_BEFORE_ORACLE_SELECTION",
                   stage_deadline_awake=end,
                   correction="Use the 1694 floor-reader initializer adapter for 1705 starts 1–15 at 83 cards. "
                              "Keep the successful original smoothers and every frozen transform, seed, "
                              "iteration and per-start limit.")
    else:
        end = begin("STAGE1", 3000)
    paths = archived_paths()
    jobs = [job for tag in PLANTS for job in proposal_jobs(tag, paths[tag], cap=210)]
    # Round robin across the two decks, including the two longer stock starts.
    jobs = [job for pair in zip(jobs[:STARTS], jobs[STARTS:], strict=True) for job in pair]
    if resume:
        first = read(OUT / "STAGE1_TIMINGS.json")
        jobs = [job for job in jobs if not valid(first.get(job[0]))]
        timings = first | supervise("STAGE1_RETRY", jobs, end)
    else:
        timings = supervise("STAGE1", jobs, end)
    choices = {tag: choose(tag, paths[tag][0], timings) for tag in PLANTS}
    checkpoint("STAGE1_SELECTION", status="SELECTED_BY_REPLAY", choices=choices)
    grades = {}
    for tag, case in paths.items():
        grades[tag] = {str(row["index"]): oracle(case[0], read(ROOT / row["candidate"]["path"]),
                                               case[2]) for row in choices[tag]["scores"]}
    checkpoint("STAGE1", status="COMPLETE" if all(v["status"] == "SELECTED"
               for v in choices.values()) else "STARTS_INCOMPLETE", choices=choices, oracle=grades)


def stage1_resume():
    stage1(resume=True)


def stage1b():
    from ss1686_moves import prefix_hits

    core = read(OUT / "STAGE1.json")
    paths = archived_paths()
    cases = []
    for tag in PLANTS:
        choice = core["choices"][tag]
        if choice.get("best") and core["oracle"][tag][str(choice["best"]["index"])]["wrong_rows"] > 6:
            cases.append(tag)
    if not cases:
        checkpoint("STAGE1B", status="NOT_NEEDED", choices={})
        return
    end = begin("STAGE1B", 1500)
    jobs = [rerank_job(tag, paths[tag], core["choices"][tag]) for tag in cases]
    timings = supervise("STAGE1B", jobs, end)
    answer_free = {}
    for tag in cases:
        tag_prefix = bulk(f"{tag}-rerank", "proposal")
        history = read(tag_prefix.with_suffix(".progress.json"))
        timing = timings.get(f"{tag}-rerank")
        if not history or history["best"] is None:
            continue
        if not history["final"] and valid(timing):
            raise RuntimeError(f"Reranking exited early for {tag}")
        better = history["best"]["hits"] > core["choices"][tag]["best"]["hits"]
        summary = {k: v for k, v in history.items() if k != "proposals"}
        summary["proposals"] = [{k: v for k, v in item.items() if k not in {"q", "T"}}
                                for item in history["proposals"]]
        answer_free[tag] = dict(history=summary, promoted=better, timing=timing,
                                proposal=pin(tag_prefix.with_suffix(".json")),
                                soft=pin(tag_prefix.with_suffix(".npz")))
        assert prefix_hits(read(paths[tag][0]), read(tag_prefix.with_suffix(".json"))) == history["best"]["hits"]
    checkpoint("STAGE1B_SELECTION", status="SELECTED_BY_REPLAY", choices=answer_free)
    for tag, record in answer_free.items():
        packet, _, truth = paths[tag]
        record["oracle"] = oracle(packet, read(ROOT / record["proposal"]["path"]), truth)
        trace = read(bulk(f"{tag}-rerank", "proposal").with_suffix(".progress.json"))
        record["evaluated_oracle"] = [dict(ordinal=item["ordinal"], **oracle(packet, item, truth))
                                      for item in trace["proposals"]]
    complete = all(answer_free.get(tag, {}).get("history", {}).get("final") for tag in cases)
    checkpoint("STAGE1B", status="COMPLETE" if complete else "INCOMPLETE",
               attempted=cases, choices=answer_free)


def chosen_plants():
    base, rerank = (read(OUT / f"{stage}.json") for stage in ("STAGE1", "STAGE1B"))
    choices = {}
    for tag in PLANTS:
        row = base["choices"][tag]
        if row.get("best") is None:
            continue
        revised = rerank["choices"].get(tag, {})
        if revised.get("promoted"):
            guesses = revised["proposal"]
            hits = revised["history"]["best"]["hits"]
            diagnose = revised["oracle"]
        else:
            guesses = row["proposal"]
            hits = row["best"]["hits"]
            diagnose = base["oracle"][tag][str(row["best"]["index"])]
        choices[tag] = dict(proposal=guesses, hits=hits, oracle=diagnose,
                            admitted=row["status"] == "SELECTED" and diagnose["wrong_rows"] <= 6)
    admitted = [tag for tag, row in choices.items() if row["admitted"]]
    if not admitted and choices:
        admitted = [min(choices, key=lambda tag: (choices[tag]["oracle"]["wrong_rows"],
                                                  -choices[tag]["hits"], tag))]
    return choices, admitted


def rerank_job(tag, case, choice):
    candidates = [ROOT / item["candidate"]["path"] for item in choice["scores"]]

    def params(started, cap):
        return ("rerank", *case[:2], selected(tag), bulk(f"{tag}-rerank", "proposal"),
                started + cap - 2, *candidates)

    return f"{tag}-rerank", "wt1713_worker.py", params, 1500


def solve_panel(stage, cases, selections, end, *, rerank=False):
    """Interleave proposal starts, ranked searches and their exact fallbacks."""
    trials = {tag: [] for tag in cases}
    final = {}
    jobs = []
    for tag, case in cases.items():
        root = read(case[1])
        assert root["root_complete"]
        if root["status"] == "UNSAT" and not root["root_consistent"]:
            final[tag] = dict(status="PROVED_KEYLESS", engine="root")
        elif tag in selections:
            initial, _ = budgets(tag)
            jobs.append(search_job(tag, case, ROOT / verify(selections[tag]["proposal"])["path"],
                                   "ranked", initial))
        else:
            assert root["status"] == "ROOT_COMPLETE" and root["root_consistent"]
            jobs.extend(proposal_jobs(tag, case, cap=210))

    def after(label, timings):
        tag, action = label.rsplit("-", 1)
        case = cases[tag]
        ranked_cap, exact_cap = budgets(tag)
        if action.startswith("start"):
            if not all(f"{tag}-start{i:02d}" in timings for i in range(STARTS)):
                return []
            choice = choose(tag, case[0], timings)
            selections[tag] = choice
            if choice["status"] == "SELECTED":
                if rerank:
                    return [rerank_job(tag, case, choice)]
                return [search_job(tag, case, selected(tag), "ranked", ranked_cap)]
            final[tag] = dict(status="PROPOSAL_INCOMPLETE")
            return []
        if action == "rerank":
            prefix = bulk(f"{tag}-rerank", "proposal")
            trace = read(prefix.with_suffix(".progress.json")) or {}
            if not trace.get("final"):
                final[tag] = dict(status="RERANK_INCOMPLETE")
                return []
            proposal = prefix.with_suffix(".json")
            hits = trace["best"]["hits"]
            if hits > selections[tag]["best"]["hits"]:
                selections[tag].update(proposal=pin(proposal), soft=pin(proposal.with_suffix(".npz")),
                                       reranked_replay=hits)
            return [search_job(tag, case, ROOT / selections[tag]["proposal"]["path"], "ranked", ranked_cap)]
        result = decision(tag, action, case, timings[label])
        trials[tag].append(result)
        if action == "ranked" and result["status"] in {"TIME_CAP", "MEMORY_CAP"}:
            proposal = ROOT / selections[tag]["proposal"]["path"]
            return [search_job(tag, case, proposal, "exact", exact_cap)]
        final[tag] = result
        return []

    timings = supervise(stage, jobs, end, after)
    report = {}
    for tag, case in cases.items():
        if tag not in final:
            for action in ("ranked", "exact"):
                label = f"{tag}-{action}"
                if label in timings and not any(row["engine"] == action for row in trials[tag]):
                    trials[tag].append(decision(tag, action, case, timings[label]))
        report[tag] = dict(decision=final.get(tag, dict(status="STAGE_TIME_LIMIT")),
                           trials=trials[tag], selection=selections.get(tag),
                           inputs=[pin(path) for path in case[:2]])
    return checkpoint(f"{stage}_DECISIONS", status="SEALED_BEFORE_GRADING", cases=report)


def budgets(tag):
    return (600, 300) if tag.endswith("-shuffle") else (1800, 900)


def grade_decisions(decisions, answers):
    from nj1606_common import grade

    result = {}
    for tag, item in decisions["cases"].items():
        decision_row = item["decision"]
        row = result[tag] = dict(status=decision_row["status"])
        if row["status"] != "CERTIFIED" or tag not in answers:
            continue
        packet = read(ROOT / verify(item["inputs"][0])["path"])
        key = read(ROOT / verify(decision_row["witness"])["path"])
        grade_row = grade(packet, read(answers[tag]), key, "L1249")
        row.update({k: grade_row[k] for k in ("correct", "total", "hidden",
                    "ciphertext_equivalent", "text_sha256", "residuals")})
        row["qualifies"] = (row["correct"] >= .98 * row["total"]
                            and row["ciphertext_equivalent"])
        row["oracle_key"] = oracle(ROOT / item["inputs"][0]["path"], key, answers[tag])
    return result


def stage2():
    end = begin("STAGE2", 5400)
    paths = archived_paths()
    choices, admitted = chosen_plants()
    if not admitted:
        checkpoint("STAGE2", status="NO_PROPOSALS", choices=choices)
        return
    cases = {tag: paths[tag][:2] for tag in admitted}
    parent = admitted[0]
    shuffle = f"{parent}-shuffle"
    null_case = (bulk(shuffle, "packet.json"), bulk(shuffle, "root.json"))
    evidence = bulk(shuffle, "evidence.json")
    prep = supervise("STAGE2_PREP", [(shuffle, "wt1713_worker.py",
                     ("shuffle_case", *paths[parent][:2], *null_case, evidence), 120)], end)
    assert valid(prep.get(shuffle)) and evidence.is_file()
    cases[shuffle] = null_case
    checkpoint("STAGE2_PLAN", status="ADMITTED", choices=choices, selected=admitted,
               shuffle=shuffle, shuffle_evidence=read(evidence), limits={tag: budgets(tag) for tag in cases})
    decisions = solve_panel("STAGE2", cases, {tag: choices[tag] for tag in admitted}, end)
    grades = grade_decisions(decisions, {tag: paths[tag][2] for tag in admitted})
    checkpoint("STAGE2", status="COMPLETE", grade=grades,
               shuffle_failed=grades[shuffle]["status"] == "CERTIFIED")


def stage3():
    from ws1709_generate import CUTS, GEOMETRY
    from ws1709_panel import check_code, publish
    from wt1713_panel import BOOKS, answer_path, local

    open_grade = read(OUT / "STAGE2.json")
    if not any(row.get("qualifies") for row in open_grade.get("grade", {}).values()):
        checkpoint("STAGE3", status="NO_ARCHIVED_READ", generated=0)
        return
    if open_grade["shuffle_failed"]:
        checkpoint("STAGE3", status="SHUFFLE_KEY_FOUND", generated=0)
        return
    if remaining() < 6000:
        checkpoint("STAGE3", status="LESS_THAN_100_MINUTES", generated=0)
        return
    end = begin("STAGE3", remaining())
    source_data = bulk("sealed", "sources.json")
    sources = supervise("STAGE3_SOURCES", [("public-books", "wt1713_panel.py",
                        ("sources", source_data), 300)], end)
    assert valid(sources.get("public-books")), sources
    adapters = [ROOT / f"scripts/{name}.py" for name in (
        "wt1713_run", "wt1713_worker", "wt1713_rerank", "wt1713_panel")]
    transport = [ROOT / f"scripts/{name}.py" for name in (
        "ws1709_worker", "ws1709_generate", "nj1606_common", "h43_1607_packets",
        "rx1254_soft", "nh1266_soft", "ss1686_moves")]
    old_freeze = read(OLD / "FREEZE.json")
    stage2_plan = read(OUT / "STAGE2_PLAN.json")
    base = read(OUT / "STAGE1.json")["choices"]
    certified_uses_base = any(
        grade.get("qualifies") and stage2_plan["choices"][tag]["proposal"] == base[tag]["proposal"]
        for tag, grade in open_grade["grade"].items())
    use_reranking = not certified_uses_base
    frozen = OUT / "FREEZE.json"
    checkpoint("FREEZE", status="BEFORE_GENERATION", sources=read(source_data),
               framing=dict(cards=83, letters=1027, messages=9, alphabet=27,
                            readers="floor(83*x/27)", law="L1249", geometry=pin(GEOMETRY),
                            shuffle_cuts=CUTS),
               code=check_code() | {str(p.relative_to(ROOT)): pin(p) for p in [*adapters, *transport]},
               native=verify(old_freeze["native"]), ranker=verify(old_freeze["ranker"]),
               start_schedule=pin(SCHEDULE), repair_settings=pin(REPAIR),
               proposal=dict(starts=16, seconds_each=210,
                             select="Maximum supplied replay, then minimum loss, then schedule index",
                             use_reranking=use_reranking, rerank_seconds_each=1500,
                             rerank_select="Use only a strict improvement in supplied replay"),
               budgets=dict(plant_ranked=1800, plant_exact=900, shuffle_ranked=600,
                            shuffle_exact=300, rss_bytes=5 << 30, single_thread_workers=2),
               rule="At least 3 of 4 with 98% agreement and a legal all-nine replay; all four matched "
                    "controls must finish the procedure without a legal key. Record caps and proofs separately.",
               generation=f"{sys.executable} -B scripts/wt1713_panel.py generate <freeze-commit> "
                          f"{(OUT / 'SEALED_INPUTS.json').relative_to(ROOT)}",
               source_seed_schedule="1713000000 + 100 * plant index + retry index up to 31",
               shuffle_seed_schedule="17131000 + plant index",
               key_seeds="Each draw uses independent system entropy held in the evaluator.")
    commit = publish([*adapters, frozen], "Freeze the 83-card whole-text practice panel")
    if remaining() < 6000:
        checkpoint("STAGE3", status="LESS_THAN_100_MINUTES_AFTER_FREEZE", generated=0,
                   freeze_commit=commit)
        return
    sealed = OUT / "SEALED_INPUTS.json"
    generation = supervise("STAGE3_GENERATE", [("sealed-generate", "wt1713_panel.py",
                             ("generate", commit, sealed), 360)], end)
    assert valid(generation.get("sealed-generate")), generation
    input_commit = publish([sealed], "Seal the 83-card practice inputs before search")
    published = read(sealed)
    tags = [*BOOKS, *(f"{tag}-shuffle" for tag in BOOKS)]
    cases = {tag: local(tag) for tag in tags}
    for tag in cases:
        for kind, path in zip(("packet", "root"), cases[tag], strict=True):
            verify(published["inputs"][tag][kind], path)
    decisions = solve_panel("STAGE3", cases, {}, end, rerank=use_reranking)
    decision_commit = publish([OUT / "STAGE3_DECISIONS.json"],
                              "Seal 83-card practice decisions before grading")
    answers = {}
    for tag in BOOKS:
        path = answer_path(tag)
        verify(published["evaluator_commitments"][tag], path)
        answers[tag] = path
    grades = grade_decisions(decisions, answers)
    positives = sum(grades[tag].get("qualifies", False) for tag in BOOKS)
    controls = [grades[f"{tag}-shuffle"]["status"] for tag in BOOKS]
    classified = {"PROVED_KEYLESS", "PROVED_ABOVE_BOUND", "TIME_CAP", "MEMORY_CAP", "CERTIFIED"}
    complete = all(status in classified for status in controls)
    outcome = ("PASS" if positives >= 3 and complete and "CERTIFIED" not in controls else
               "INCOMPLETE" if not complete else "DID_NOT_PASS")
    checkpoint("STAGE3", status=outcome, generated=4, grade=grades, plants_qualified=positives,
               proved_keyless=controls.count("PROVED_KEYLESS"),
               capped_silent=sum(s in {"PROVED_ABOVE_BOUND", "TIME_CAP", "MEMORY_CAP"} for s in controls),
               shuffle_keys=controls.count("CERTIFIED"), freeze_commit=commit,
               input_commit=input_commit, decision_commit=decision_commit)


def main():
    environment(WORK / "wt1713_tmp")
    interruptible()
    for operation in sys.argv[1:]:
        try:
            globals()[operation]()
        except BaseException as error:
            checkpoint(operation.upper(), status="FAILED", error=f"{type(error).__name__}: {error}")
            raise


if __name__ == "__main__":
    main()
