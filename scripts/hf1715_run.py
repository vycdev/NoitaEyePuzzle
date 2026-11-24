"""One-worker controller for the sealed L1249 practice panel."""
from datetime import datetime, timezone
import hashlib
import os
from pathlib import Path
import subprocess
import sys
from time import sleep

from ft1578_runtime import Child, GIB, ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
import hl1712_run as previous
import sp1710_fresh as frozen
import sp1710_run as historical

OUT = ROOT / "results/handoff57_1715_20261124"
WORK = ROOT / "generated/handoff57_1715"
TMP = WORK / "tmp"
RUNS = WORK / "runs"
BASE = previous.OUT
BASE_FREEZE = BASE / "FREEZE.json"
INPUT_SEAL = BASE / "SEALED_INPUTS.json"
FREEZE_COMMIT = "21ea8b1a9"
INPUT_COMMIT = "2e525c3ea"
ANCHOR = "2026-11-24T02:10:03+00:00"
HARD_SECONDS = 14400
PANEL_RESERVE = 1500
OPEN_EN, OPEN_FI = previous.OPENED
REGRESSION = previous.REPLAY


def initialize():
    for directory in (OUT, TMP, RUNS):
        directory.mkdir(parents=True, exist_ok=True)
    environment(TMP)
    interruptible()
    if not (OUT / "START.json").exists():
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(ANCHOR)).total_seconds()
        write(OUT / "START.json", dict(start_utc=ANCHOR, start_awake=awake() - elapsed,
                                      hard_awake_seconds=HARD_SECONDS, clock="CLOCK_UPTIME_RAW",
                                      free_bytes=free_disk()))


def hard_end():
    return read(OUT / "START.json")["start_awake"] + HARD_SECONDS


def checkpoint(label, **fields):
    left = hard_end() - awake()
    row = dict(utc=utc(), awake_seconds=round(HARD_SECONDS - left, 3),
               remaining_awake_seconds=round(left, 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status"), row["awake_seconds"], flush=True)
    return row


def begin(stage, limit):
    path = OUT / f"STAGE{stage}_START.json"
    if not path.exists():
        end = min(hard_end(), hard_end() - HARD_SECONDS + limit if stage == 0 else awake() + limit)
        checkpoint(path.stem, status="RUNNING", deadline_awake=end, free_bytes=free_disk())
    end = read(path)["deadline_awake"]
    if awake() >= end:
        raise TimeoutError(f"Stage {stage} reached its awake-time limit")
    return end


def launch(entry, args, label, cap, end):
    actual = min(cap, end - awake())
    if actual < 2:
        raise TimeoutError(label)
    if entry == "sp1710_worker.py":
        entry = "hf1715_worker.py"
    log = TMP / f"{label}.log"
    worker = Child(entry, args, log, actual)
    try:
        while worker.poll("threads" if worker.peak_threads > 1 else None) is None:
            sleep(.25)
    finally:
        if worker.result is None:
            worker.poll("interrupted")
        timing = worker.result | dict(log=pin(log), entry=entry, label=label)
        write(log.with_suffix(".timing.json"), timing)
        print(label, timing["returncode"], timing["watchdog"], round(timing["awake_seconds"], 2), flush=True)
    return timing


def output(name):
    return RUNS / f"{name}.json"


def bind(schedule, caps):
    previous.bind(schedule, proposal_cap=caps["proposal"], engine_cap=caps["engine"])
    frozen.launch = historical.launch = launch
    frozen.output = historical.output = output


def git_blob(commit, path):
    return subprocess.check_output(["git", "show", f"{commit}:{path.relative_to(ROOT)}"],
                                   cwd=ROOT, timeout=30)


def match_commit(commit, path):
    assert git_blob(commit, path) == path.read_bytes(), f"Git pin mismatch for {path.name}"


def packet_pairs(entries):
    return {tag: previous.pinned_pair(row) for tag, row in entries.items()}


def verify_baseline():
    import numpy
    import scipy

    match_commit(FREEZE_COMMIT, BASE_FREEZE)
    spec = read(BASE_FREEZE)
    assert (sys.version.split()[0], numpy.__version__, scipy.__version__) == (
        spec["python"], spec["numpy"], spec["scipy"])
    for item in (*spec["code"], *spec["inherited_code"], *spec["native"].values(), spec["pysolvers"]):
        verify(item)
    return spec


def stage0():
    from nj1606_common import replay
    from sc1409_replay_io import text_hash
    from ss1686_moves import prefix_hits

    end = begin(0, 900)
    spec = verify_baseline()
    match_commit(INPUT_COMMIT, INPUT_SEAL)
    seal = read(INPUT_SEAL)
    assert set(seal["inputs"]) == {tag + suffix for tag in previous.PANEL for suffix in ("", "-shuffle")}
    pairs = {}
    for tag, row in seal["inputs"].items():
        pairs[tag] = {field: verify(row[field]) for field in ("packet", "root")}
    opened = read(BASE / "OPENED_INPUTS.json")
    pair = previous.pinned_pair(opened["inputs"][OPEN_FI])
    selected = read(BASE / "OPENED_DECISIONS.json")["cases"][OPEN_FI]["selection"]
    proposal = ROOT / verify(selected["proposal"])["path"]
    original = read(BASE / "STAGE1.json")["plants"][OPEN_FI]
    packet = read(pair[0])
    scores = selected["scores"]
    ranking = min((-row["prefix_hits"], row["loss"], row["index"]) for row in scores if "loss" in row)
    assert selected["complete"] and len(scores) == 16 and ranking[2] == selected["index"]
    assert prefix_hits(packet, read(proposal)) == selected["prefix_hits"] == 960
    bind(BASE_FREEZE, spec["caps"])
    run = frozen.primary("stage0-finnish", pair, selected, end)
    assert run["status"] == "REPLAY", run["status"]
    key = read(ROOT / verify(run["raw"])["path"])["certificate"]["witness"]
    digest = text_hash(key["plaintext"])
    physical = replay(packet, key, "L1249")
    assert digest == original["text_sha256"]
    return checkpoint("STAGE0", status="PASS", input_commit=INPUT_COMMIT, freeze_commit=FREEZE_COMMIT,
                      inputs=pairs, evaluator_access=False, proposal=selected["proposal"],
                      selection_rechecked_from_archived_16_scores=True, finnish=run,
                      text_sha256=digest, independent=physical)


def opened_cases():
    intake = read(BASE / "OPENED_INPUTS.json")
    archive = read(previous.ARCHIVED / "SEALED_INPUTS.json")
    pairs = packet_pairs({tag: intake["inputs"][tag]
                          for tag in (OPEN_EN, OPEN_FI, OPEN_EN + "-shuffle")})
    pairs[REGRESSION] = previous.pinned_pair(archive["inputs"][REGRESSION])
    open_truth = {tag: ROOT / verify(row)["path"] for tag, row in intake["commitments"].items()}
    open_truth[REGRESSION] = ROOT / verify(archive["commitments"][REGRESSION])["path"]
    selected = {tag: row["selection"] for tag, row in read(BASE / "OPENED_DECISIONS.json")["cases"].items()
                if tag in (OPEN_EN, OPEN_FI)}
    selected[REGRESSION] = read(BASE / "ARCHIVE_REPLAY.json")["selection"]
    return pairs, open_truth, selected


def diagnose():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = begin(1, 3600)
    pairs, truths, selected = opened_cases()
    results = {}
    for tag, selection in selected.items():
        winner = ROOT / verify(selection["proposal"])["path"]
        starts = [winner.parent / f"{tag}.start-{i:02d}.json" for i in range(16)]
        raw = output(f"{tag}.diagnosis")
        timing = launch("hf1715_diagnose.py", (pairs[tag][0], truths[tag],
                        historical.ASSETS / "rank.dylib", raw, *starts), f"{tag}-diagnosis", 210, end)
        assert historical.good(timing), timing
        measured = read(raw)
        assert measured["status"] == "PASS"
        assert len(measured["starts"]) == 16
        for saved, replayed in zip(selection["scores"], measured["starts"], strict=True):
            assert saved["prefix_hits"] == replayed["supplied_hits"]
        results[tag] = dict(selected_index=selection["index"], timing=timing, raw=pin(raw),
                            starts=measured["starts"])
    return checkpoint("DIAGNOSIS", status="OPENED_ONLY", cases=results)


def handoff(tag, pair, selection, end):
    from hf1715_rerank import CAP

    original = ROOT / verify(selection["proposal"])["path"]
    soft = original.with_suffix(".npz")
    reranked, receipt = output(f"{tag}.reranked"), output(f"{tag}.handoff")
    timing = launch("hf1715_worker.py", ("rerank", *pair, original, soft,
                    historical.ASSETS / "rank.dylib", reranked, receipt), f"{tag}-handoff", CAP, end)
    if not historical.good(timing):
        status = "TIME_CAP" if timing["watchdog"] == "time" else "ERROR"
        return selection | dict(handoff=dict(status=status, timing=timing))
    info, proposal = read(receipt), read(reranked)
    assert info["before"] == selection["prefix_hits"] and info["after"] == proposal["prefix_hits"]
    result = dict(handoff=info | dict(timing=timing, receipt=pin(receipt)),
                  original_proposal=selection["proposal"], original_first=selection["first"])
    if info["status"] == "IMPROVED":
        first = historical.make_first(proposal, soft, output(f"{tag}.reranked-first"),
                                      selected_start=selection["index"])
        result.update(proposal=pin(reranked), first=pin(first), prefix_hits=info["after"])
    return selection | result


def primary_and_repair(tag, pair, selection, caps, end):
    primary = frozen.primary(tag, pair, selection, end)
    case = dict(selection=selection, primary=primary)
    if primary["status"] in ("TIME_CAP", "ERROR"):
        case["repair"] = historical.run_proof(tag, "repair", f"{tag}.repair", caps["repair"], end,
                                              pair=pair, first=ROOT / verify(selection["first"])["path"])
    return case


def matched_shuffle(tag, pairs, selection, cap, end):
    from ss1686_moves import adapter, prefix_hits

    null = tag + "-shuffle"
    assert adapter(read(pairs[null][0])) == adapter(read(pairs[tag][0]))
    assert pin(pairs[null][1])["sha256"] == pin(pairs[tag][1])["sha256"]
    first = ROOT / verify(selection["first"])["path"]
    assert prefix_hits(read(pairs[null][0]), read(first)["guess"]) == selection["prefix_hits"]
    assert end - awake() >= cap + 2, f"Full shuffle budget unavailable for {null}"
    run = historical.run_proof(null, "shuffle", f"{null}.proof", cap, end,
                               pair=pairs[null], first=first)
    assert run["timing"]["cap_awake_seconds"] == cap
    assert run["status"] in ("LEGAL_KEY", "PROVED_KEYLESS", "TIME_CAP"), run["status"]
    return run


def develop():
    from hf1715_rerank import CAP, MENU, SWEEPS, TRIALS

    end = begin(1, 3600)
    diagnosis = read(OUT / "DIAGNOSIS.json")
    assert diagnosis["status"] == "OPENED_ONLY"
    config = verify_baseline()
    caps = config["caps"]
    bind(BASE_FREEZE, caps)
    checkpoint("CHANGE", status="DECLARED_BEFORE_TRIALS", diagnosis=pin(OUT / "DIAGNOSIS.json"),
               method="Rerank used rows over the full legal menu with anchored single-occurrence "
                      "glyph transport votes and root domains. Select row updates by exact affected "
                      "route replay. Adopt only a strict gain in supplied replay. Reuse the frozen "
                      "engine, repair and shuffle search with the resulting proposal.",
               candidates=MENU, tested_per_row=TRIALS, sweeps=SWEEPS, extra_awake_cap=CAP,
               caps=caps, inputs=[OPEN_EN, OPEN_FI, REGRESSION, OPEN_EN + "-shuffle"])
    pairs, truths, selected = opened_cases()
    cases, grades = {}, {}
    for tag in (OPEN_EN, OPEN_FI, REGRESSION):
        chosen = handoff(tag, pairs[tag], selected[tag], end)
        cases[tag] = primary_and_repair(tag, pairs[tag], chosen, caps, end)
        grades[tag] = previous.grade_case(cases[tag], read(pairs[tag][0]), read(truths[tag]))
        checkpoint("DEVELOPMENT_PROGRESS", status="OPENED_ONLY", cases=cases, grades=grades)
    null = matched_shuffle(OPEN_EN, pairs, cases[OPEN_EN]["selection"], caps["shuffle"], end)
    good = (all(grade["qualifying"] for grade in grades.values())
            and all(case["selection"]["handoff"]["status"] not in ("TIME_CAP", "ERROR")
                    for case in cases.values())
            and null["status"] in ("TIME_CAP", "PROVED_KEYLESS"))
    return checkpoint("STAGE1", status="PASS_V2" if good else "DID_NOT_PASS_V2",
                      cases=cases, grades=grades, shuffle=null)


def git(*args, check=True, capture=False):
    timeout = min(60, hard_end() - awake() - 2)
    if timeout <= 0:
        raise TimeoutError("No awake time left for Git publication")
    return subprocess.run(["git", "-c", "pack.threads=1", *map(str, args)], cwd=ROOT,
                          text=True, check=check, capture_output=capture, timeout=timeout)


def publish(title, paths):
    assert not git("diff", "--cached", "--name-only", capture=True).stdout.strip()
    git("add", "--", *paths)
    subprocess.run([sys.executable, "-B", "scripts/check_artifact_budget.py"], cwd=ROOT,
                   check=True, timeout=min(40, hard_end() - awake()))
    git("diff", "--cached", "--check")
    git("commit", "-m", title)
    for _ in range(6):
        if git("push", "origin", "main", check=False).returncode == 0:
            return git("rev-parse", "HEAD", capture=True).stdout.strip()
        git("pull", "--rebase", "origin", "main")
    raise RuntimeError("Origin main advanced during six publication attempts")


def selected_pipeline(config, development, remaining):
    from hf1715_rerank import CAP

    baseline = config["estimated_solve_awake_seconds"]
    extra = len(previous.PANEL) * CAP
    if development["status"] == "PASS_V2" and remaining >= baseline + extra + PANEL_RESERVE:
        return "v2", baseline + extra
    return "1712", baseline


def preregister():
    config = verify_baseline()
    development = read(OUT / "STAGE1.json")
    assert development["status"] in ("PASS_V2", "DID_NOT_PASS_V2")
    version, forecast = selected_pipeline(config, development, hard_end() - awake())
    code = [ROOT / "scripts" / f"hf1715_{name}.py" for name in ("run", "worker", "diagnose", "rerank")]
    paths = [OUT / f"{label}.json" for label in
             ("START", "STAGE0_START", "STAGE0", "STAGE1_START", "DIAGNOSIS", "CHANGE", "STAGE1")]
    checkpoint("PREREGISTRATION", status="FROZEN_BEFORE_SEALED_PACKET_PARSE", pipeline=version,
               baseline=pin(BASE_FREEZE), baseline_commit=FREEZE_COMMIT, input_seal=pin(INPUT_SEAL),
               input_commit=INPUT_COMMIT, code=[pin(path) for path in code],
               open_development=pin(OUT / "STAGE1.json"), declared_change=pin(OUT / "CHANGE.json"),
               caps=config["caps"], cards=57, supplied=960, hidden=67, tags=list(previous.PANEL),
               forecast_awake_seconds=forecast, reserve_awake_seconds=PANEL_RESERVE,
               scheduling="All 16 starts and whole-message engine by plant, then four full-budget "
                          "matched shuffle searches, then exact repair for capped or errored engines.",
               rerank_timeout="Keep the original selected proposal if the extra worker caps or errors.",
               pass_rule=dict(minimum_plants=3, minimum_correct=1007, total_letters=1027,
                              legal_ciphertext_equivalence=True, exact_message_replays=9,
                              shuffles_with_key=0, shuffle_full_budget=True,
                              shuffle_cap_treatment="Report capped and proved keyless separately.",
                              scope="Synthetic practice with 960 supplied letters."),
               read_boundary="The solve command serves only eight solver packets and roots to the blind "
                             "workers. A separately invoked grader reads answers after decisions are pushed.",
               worker_count=1, rss_limit_bytes=5*GIB,
               command="python -B scripts/hf1715_run.py",
               stages=["precheck", "diagnose", "develop", "preregister", "solve-sealed", "grade-sealed"])
    commit = publish(f"Preregister the 57-card practice panel with {version}",
                     [*code, *paths, OUT / "PREREGISTRATION.json", WORK / ".gitignore"])
    return checkpoint("PREREGISTRATION_PUSH", status="PUSHED", commit=commit, pipeline=version)


def verify_publication(label, filename):
    published = read(OUT / f"{label}_PUSH.json")
    assert published["status"] == "PUSHED"
    path = OUT / filename
    match_commit(published["commit"], path)
    git("merge-base", "--is-ancestor", published["commit"], "refs/remotes/origin/main")
    return published["commit"], read(path)


def protect_evaluator():
    blocked = previous.WORK / "sealed-evaluator"

    def guard(event, args):
        if event != "open" or not isinstance(args[0], (str, bytes, Path)):
            return
        path = Path(os.fsdecode(args[0])).resolve()
        if path.is_relative_to(blocked):
            raise PermissionError("Read of sealed practice answers attempted during solving")

    sys.addaudithook(guard)


def solve_sealed():
    prereg_commit, plan = verify_publication("PREREGISTRATION", "PREREGISTRATION.json")
    config = verify_baseline()
    match_commit(INPUT_COMMIT, INPUT_SEAL)
    for spec in (*plan["code"], plan["baseline"], plan["input_seal"]):
        verify(spec)
    end = begin(2, HARD_SECONDS) - 180
    if hard_end() - awake() < plan["forecast_awake_seconds"] + PANEL_RESERVE:
        return checkpoint("STAGE2", status="SEALED_UNOPENED_TIME_LIMIT", forecast=plan["forecast_awake_seconds"],
                          reserve=PANEL_RESERVE, preregistration_commit=prereg_commit)
    protect_evaluator()
    pairs = packet_pairs(read(INPUT_SEAL)["inputs"])
    caps = plan["caps"]
    assert caps == config["caps"]
    bind(BASE_FREEZE, caps)
    decisions = {}

    def progress():
        checkpoint("SOLVER_PROGRESS", status="SOLVER_ONLY", cases=decisions)

    for tag in plan["tags"]:
        selection = frozen.select(tag, pairs[tag], end)
        assert selection["complete"] and selection["proposal"], f"Incomplete start set for {tag}"
        assert all(row["timing"]["cap_awake_seconds"] == caps["proposal"]
                   for row in selection["scores"])
        if plan["pipeline"] == "v2":
            selection = handoff(tag, pairs[tag], selection, end)
        primary = frozen.primary(tag, pairs[tag], selection, end)
        assert primary["timing"]["cap_awake_seconds"] == caps["engine"]
        decisions[tag] = dict(selection=selection, primary=primary)
        progress()
    for tag in plan["tags"]:
        decisions[tag + "-shuffle"] = matched_shuffle(tag, pairs, decisions[tag]["selection"],
                                                       caps["shuffle"], end)
        progress()
    for tag in plan["tags"]:
        case = decisions[tag]
        if case["primary"]["status"] not in ("TIME_CAP", "ERROR"):
            continue
        first = ROOT / verify(case["selection"]["first"])["path"]
        repair = historical.run_proof(tag, "repair", f"{tag}.repair", caps["repair"], end,
                                      pair=pairs[tag], first=first)
        assert repair["timing"]["cap_awake_seconds"] == caps["repair"]
        case["repair"] = repair
        progress()

    checkpoint("SEALED_DECISIONS", status="SEALED_BEFORE_EVALUATION", complete=True,
               pipeline=plan["pipeline"], cases=decisions, input_seal=plan["input_seal"],
               preregistration_commit=prereg_commit, input_commit=INPUT_COMMIT)
    commit = publish("Seal all eight 57-card practice decisions before grading",
                     [OUT / "STAGE2_START.json", OUT / "PREREGISTRATION_PUSH.json",
                      OUT / "SEALED_DECISIONS.json"])
    return checkpoint("DECISIONS_PUSH", status="PUSHED", commit=commit, preregistration_commit=prereg_commit)


def grade_sealed():
    if read(OUT / "STAGE2.json") is not None:
        return
    decision_commit, sealed = verify_publication("DECISIONS", "SEALED_DECISIONS.json")
    assert sealed["complete"] and set(sealed["cases"]) == {
        tag + suffix for tag in previous.PANEL for suffix in ("", "-shuffle")}
    assert awake() + 60 < hard_end()
    intake = read(ROOT / verify(sealed["input_seal"])["path"])
    grades = previous.grade_panel(intake, sealed["cases"], previous.PANEL)
    controls = grades["shuffles"]
    exhausted = [tag for tag, row in controls.items() if row["status"] == "PROVED_KEYLESS"]
    capped = [tag for tag, row in controls.items() if row["status"] == "TIME_CAP"]
    legal = [tag for tag, row in controls.items() if row["status"] == "LEGAL_KEY"]
    assert len(exhausted) + len(capped) + len(legal) == len(controls) == 4
    for tag, row in grades["plants"].items():
        selection = sealed["cases"][tag]["selection"]
        row["handoff"] = selection.get("handoff", {}).get("status")
        row["before_handoff_hits"] = selection.get("handoff", {}).get("before", row["proposal_hits"])
        row["cpu_seconds"] += selection.get("handoff", {}).get("timing", {}).get("cpu_seconds", 0)
    passed = grades["qualifying"] >= 3 and not legal
    return checkpoint("STAGE2", status="PASS_PRACTICE" if passed else "DID_NOT_PASS",
                      decision_commit=decision_commit, pipeline=sealed["pipeline"],
                      exhausted_shuffles=exhausted, capped_shuffles=capped, legal_shuffles=legal,
                      **grades)


def collect():
    timings = [read(path) for path in sorted(TMP.glob("*.timing.json"))]
    labels = {row["label"]: row for row in timings}
    assert len(labels) == len(timings)
    phases = {}
    for phase, include in (
        ("precheck", lambda label: label.startswith("stage0-")),
        ("opened", lambda label: not label.startswith("stage0-") and
         (label.startswith((OPEN_EN, OPEN_FI, REGRESSION)))),
        ("sealed", lambda label: label.startswith(tuple(previous.PANEL))),
    ):
        selected = [row for label, row in labels.items() if include(label)]
        phases[phase] = dict(children=len(selected), cpu_seconds=round(
            sum(row["cpu_seconds"] for row in selected), 3))
    assert sum(row["children"] for row in phases.values()) == len(timings)
    checkpoint("RESOURCES", status="ALL_REAPED" if all(row["reaped"] for row in timings) else "INCOMPLETE",
               phases=phases, children=len(timings), reaped=sum(row["reaped"] for row in timings),
               cpu_seconds=round(sum(row["cpu_seconds"] for row in timings), 3),
               peak_rss_bytes=max((row["peak_rss_bytes"] for row in timings), default=0),
               peak_sampled_threads=max((row["peak_sampled_threads"] for row in timings), default=0),
               watchdogs={name: row["watchdog"] for name, row in labels.items() if row["watchdog"]})
    files = [pin(path) for folder in (RUNS, TMP) for path in sorted(folder.iterdir()) if path.is_file()]
    total = sum(item["bytes"] for item in files)
    discarded = []
    if total > GIB:
        decisions = read(OUT / "SEALED_DECISIONS.json") or {"cases": {}}
        keep = set()
        for case in decisions["cases"].values():
            selection = case.get("selection", {})
            for name in ("proposal", "original_proposal"):
                if selection.get(name):
                    proposal = ROOT / selection[name]["path"]
                    keep.update((proposal, proposal.with_suffix(".npz")))
        for item in sorted(files, key=lambda row: -row["bytes"]):
            path = ROOT / item["path"]
            if total <= GIB:
                break
            if path.parent == RUNS and ".start-" in path.name and path not in keep:
                discarded.append(item)
                total -= item["bytes"]
        checkpoint("RETENTION", status="HASHED_BEFORE_TRIM", retained_bytes=total, files=files,
                   removed=discarded, sealed_input_seal=pin(INPUT_SEAL), inherited_freeze=pin(BASE_FREEZE))
        for item in discarded:
            (ROOT / item["path"]).unlink()
    return checkpoint("RETENTION", status="RETAINED", retained_bytes=total, files=files,
                      removed=discarded, sealed_input_seal=pin(INPUT_SEAL), inherited_freeze=pin(BASE_FREEZE),
                      replay="Use the pinned controller commands in PREREGISTRATION.json and the inherited "
                             "start specs and build pins in the step 1712 freeze. Historical inputs were "
                             "retained in their original generated directories.")


def guarded_stage2():
    try:
        solve_sealed()
    except Exception as exc:
        checkpoint("STAGE2", status="SOLVE_INTERRUPTED_ANSWERS_CLOSED",
                   reason=str(exc) or type(exc).__name__, progress=(OUT / "SOLVER_PROGRESS.json").exists())
        raise


def main(command):
    initialize()
    if command == "precheck":
        try:
            stage0()
        except Exception as exc:
            checkpoint("STAGE0", status="FAILED", reason=str(exc) or type(exc).__name__)
            raise
    elif command == "diagnose":
        diagnose()
    elif command == "develop":
        develop()
    elif command == "preregister":
        preregister()
    elif command == "solve-sealed":
        guarded_stage2()
    elif command == "grade-sealed":
        grade_sealed()
    elif command == "collect":
        collect()
    else:
        raise ValueError(command)


if __name__ == "__main__":
    main(*sys.argv[1:])
