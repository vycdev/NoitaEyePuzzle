"""Schedule and publish the frozen 43-card practice panel case by case."""

import os
from stat import S_IMODE
import subprocess
import sys

import ld1719_runtime as runtime

OUT = runtime.ROOT / "results/sealed43_840_1724_20261124"
WORK = runtime.ROOT / "generated/sealed43_840_1724"
ORDER = tuple("sealed-" + name for name in (
    "en0-840", "fi0-840", "en0-840-shuffle", "fi0-840-shuffle", "en1-840", "fi1-840",
))
RESERVE = 1800
FREEZE_COMMIT = "dbf3ff04f"
INPUT_COMMIT = "00081ad7b"


def setup(session):
    runtime.TMP = WORK / "tmp"
    runtime.RUNS = WORK / "runs"
    runtime.START = WORK / ("STAGE0.json" if session == 1 else "STAGE0_SESSION2.json")
    runtime.environment(runtime.TMP)
    runtime.interruptible()
    runtime.RUNS.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    os.environ["GIT_TERMINAL_PROMPT"] = "0"
    os.environ["GIT_CONFIG_COUNT"] = "2"
    os.environ["GIT_CONFIG_KEY_0"] = "pack.threads"
    os.environ["GIT_CONFIG_VALUE_0"] = "1"
    os.environ["GIT_CONFIG_KEY_1"] = "fetch.parallel"
    os.environ["GIT_CONFIG_VALUE_1"] = "1"


def checkpoint(path, **row):
    now = runtime.awake()
    start = runtime.read(runtime.START)["start_awake"]
    runtime.write(path, dict(utc=runtime.utc(), awake_seconds=round(now - start, 3),
                             remaining_awake_seconds=round(runtime.hard_end() - now, 3), **row))


def origin():
    return runtime.git("ls-remote", "origin", "refs/heads/main").stdout.decode().split()[0]


def on_origin(commit, remote):
    return runtime.git("merge-base", "--is-ancestor", commit, remote, check=False).returncode == 0


def locked(intake):
    from ld1719_run import evaluator_files

    for path in evaluator_files(intake):
        assert S_IMODE(path.stat().st_mode) == 0 and not os.access(path, os.R_OK), path


def launch_full(entry, args, label, cap, end):
    if end - runtime.awake() < cap + 2:
        raise TimeoutError(f"Full allocation unavailable for {label}")
    timing = runtime.launch(entry, args, label, cap, end)
    assert timing["cap_awake_seconds"] == cap
    return timing


def solve_plant(tag, pair, state, save, pipeline, caps, rerank_cap, end):
    if "selection" not in state:
        state["selection"] = pipeline.start(tag, pair, end)
        assert all(s["timing"]["cap_awake_seconds"] == caps["proposal_cap"]
                   for s in state["selection"]["scores"])
        save()
    if "primary" not in state:
        state["primary"] = pipeline.primary(tag, pair, state["selection"], end)
        assert state["primary"]["timing"]["cap_awake_seconds"] == caps["primary_plant_cap"]
        save()
    unfinished = ("TIME_CAP", "ERROR")
    if state["primary"]["status"] not in unfinished:
        return
    if "repair" not in state:
        state["repair"] = pipeline.repair(tag, pair, state["selection"], caps["fallback_plant_cap"], end)
        assert state["repair"]["timing"]["cap_awake_seconds"] == caps["fallback_plant_cap"]
        save()
    if state["repair"]["status"] != "TIME_CAP":
        return
    if "handoff" not in state["selection"]:
        state["original_selection"] = state["selection"]
        state["selection"] = pipeline.handoff.handoff(tag, pair, state["selection"], end)
        assert state["selection"]["handoff"]["timing"]["cap_awake_seconds"] == rerank_cap
        save()
    if state["selection"]["handoff"]["status"] != "IMPROVED":
        return
    revised = state.setdefault("v2", {})
    route = tag + ".v2"
    if "primary" not in revised:
        revised["primary"] = pipeline.primary(route, pair, state["selection"], end)
        assert revised["primary"]["timing"]["cap_awake_seconds"] == caps["primary_plant_cap"]
        save()
    if revised["primary"]["status"] in unfinished and "repair" not in revised:
        revised["repair"] = pipeline.repair(route, pair, state["selection"], caps["fallback_plant_cap"], end)
        assert revised["repair"]["timing"]["cap_awake_seconds"] == caps["fallback_plant_cap"]
        save()


def summarize(tag, case, packet):
    from fl1714_develop import cpu_seconds
    from hl1712_run import witness
    from nj1606_common import replay

    if tag.endswith("-shuffle"):
        route = "shuffle"
        status = case["status"]
        key = runtime.read(runtime.at(case["raw"])).get("key") if status == "LEGAL_KEY" else None
        selection = case["matched_selection"]
    else:
        route, key = witness(case)
        if key is None and "v2" in case:
            route, key = witness(case["v2"])
            if key is not None:
                route = "v2 " + route
        status = "LEGAL_KEY" if key else "NO_KEY"
        selection = case["selection"]
        if route is None:
            route = "v2 repair" if "repair" in case.get("v2", {}) else (
                "v2 engine" if "v2" in case else "repair" if "repair" in case else "engine")
    physical = replay(packet, key, "L1249") if key else None
    supplied = sum(x is not None for body in packet["crib"] for x in body)
    key_receipt = None
    if key:
        path = runtime.output(tag + ".decision-key")
        runtime.write(path, key)
        key_receipt = runtime.pin(path)
    return dict(status=status, route=route, key=({k: key[k] for k in ("q", "T")} if key else None),
                witness=key_receipt, supplied_replay=supplied if physical else 0,
                proposal_hits=selection["prefix_hits"], physical=physical,
                cpu_seconds=cpu_seconds(case))


def solve(session):
    from ld1719_run import pair, receipt
    import ld1719_pipeline as pipeline

    preflight = runtime.read(runtime.START)
    assert preflight["status"] == "PASS"
    freeze, intake = (runtime.read(receipt(name)) for name in ("FREEZE", "SEALED_INPUTS"))
    assert set(ORDER) == set(intake["inputs"])
    locked(intake)
    caps = pipeline.bind()
    assert freeze["budgets"] == caps
    pipeline.frozen.launch = pipeline.historical.launch = pipeline.handoff.launch = launch_full
    start_path = OUT / f"STAGE1_SESSION{session}_START.json"
    end = runtime.hard_end() - RESERVE
    rerank = freeze["reranker_awake_seconds"]
    base_budget = caps["proposal_cap"] * len(freeze["starts"]) + caps["primary_plant_cap"] + caps["fallback_plant_cap"]
    if not start_path.exists():
        paths = [start_path]
        preflight_path = OUT / f"STAGE0_SESSION{session}.json"
        runtime.write(preflight_path, preflight)
        paths.append(preflight_path)
        if session == 1:
            paths.append(runtime.ROOT / "scripts/s4_1724_run.py")
        checkpoint(start_path, status="RUNNING", order=ORDER, reserve_awake_seconds=RESERVE,
                   plant_admission_awake_seconds=base_budget + rerank + 30, search_end_awake=end,
                   conditional_repeat="A strict reranker gain admits another full engine and repair when time permits.")
        runtime.publish(paths, f"Record step 1724 sealed case order and session {session} preflight")
    pairs = {tag: pair(intake["inputs"][tag]) for tag in ORDER}
    finished = {}
    reason = None
    for tag in ORDER:
        target = OUT / f"{tag}.json"
        if target.exists():
            commit = runtime.git("log", "-1", "--format=%H", "--", target).stdout.decode().strip()
            if not commit or not on_origin(commit, origin()):
                commit = runtime.publish([target], f"Seal 43-card practice decision for {tag}")
            runtime.match_commit(commit, target)
            finished[tag] = commit
            continue
        locked(intake)
        runtime.free_disk()
        progress = WORK / f"{tag}.progress.json"
        state = runtime.read(progress) or {}
        is_shuffle = tag.endswith("-shuffle")
        admission = caps["shuffle_cap"] + 30 if is_shuffle else base_budget + rerank + 30
        if state and not is_shuffle:
            if "selection" in state:
                admission -= caps["proposal_cap"] * len(freeze["starts"])
            if "primary" in state:
                admission -= caps["primary_plant_cap"]
            if "repair" in state:
                admission -= caps["fallback_plant_cap"]
            if "handoff" in state.get("selection", {}):
                admission -= rerank
                if state["selection"]["handoff"]["status"] == "IMPROVED":
                    if "primary" not in state.get("v2", {}):
                        admission += caps["primary_plant_cap"]
                    if "repair" not in state.get("v2", {}):
                        admission += caps["fallback_plant_cap"]
        if end - runtime.awake() < admission:
            reason = f"{tag} needs {admission} awake seconds before the 30-minute reserve"
            break
        print(f"Starting {tag} with {end - runtime.awake():.0f} awake seconds before reserve", flush=True)
        try:
            if is_shuffle:
                plant = tag.removesuffix("-shuffle")
                case = runtime.read(OUT / f"{plant}.json")["case"]
                selection = case.get("original_selection", case["selection"])
                state = pipeline.solve_shuffle(plant, pairs[tag], selection, caps, pairs[plant], end)
                state["matched_selection"] = {"first": selection["first"], "prefix_hits": selection["prefix_hits"]}
                runtime.write(progress, state)
            else:
                solve_plant(tag, pairs[tag], state, lambda: runtime.write(progress, state), pipeline, caps, rerank, end)
        except TimeoutError as exc:
            reason = str(exc)
            break
        locked(intake)
        summary = summarize(tag, state, runtime.read(pairs[tag][0]))
        checkpoint(target, tag=tag, session=session, freeze_commit=FREEZE_COMMIT, input_commit=INPUT_COMMIT,
                   input=intake["inputs"][tag], case=state, **summary)
        finished[tag] = runtime.publish([target], f"Seal 43-card practice decision for {tag}")
        print(tag, summary["status"], summary["route"], summary["cpu_seconds"], finished[tag], flush=True)

    remaining = [tag for tag in ORDER if tag not in finished]
    target = OUT / (f"SESSION{session}.json" if remaining else "STAGE1.json")
    pending = [runtime.pin(path) for tag in remaining if (path := WORK / f"{tag}.progress.json").exists()]
    checkpoint(target, status="UNOPENED_CONTINUATION" if remaining else "ALL_DECISIONS_PUSHED",
               session=session, finished=finished, remaining=remaining, order=ORDER, reason=reason,
               progress=pending, evaluator_locked=True)
    if remaining:
        runtime.publish([target], f"Checkpoint the sealed 43-card practice panel after session {session}")
    return remaining


def grade():
    from ld1719_run import classify, evaluator_files, pair, receipt
    import ld1719_oracle as oracle
    import ld1719_pipeline as pipeline

    seal = runtime.read(OUT / "STAGE1.json")
    assert seal["status"] == "ALL_DECISIONS_PUSHED" and set(seal["finished"]) == set(ORDER)
    assert not seal["remaining"]
    remote = origin()
    if runtime.git("cat-file", "-e", remote, check=False).returncode:
        runtime.git("fetch", "origin", "main")
    decisions = {}
    for tag, commit in seal["finished"].items():
        assert on_origin(commit, remote), (tag, commit, remote)
        path = OUT / f"{tag}.json"
        runtime.match_commit(commit, path)
        decisions[tag] = runtime.read(path)
    intake = runtime.read(receipt("SEALED_INPUTS"))
    freeze = runtime.read(receipt("FREEZE"))
    locked(intake)
    end = runtime.hard_end() - 90
    if runtime.awake() >= end:
        raise TimeoutError("No awake time remains for evaluation and closeout")
    controls = {tag: row["case"] for tag, row in decisions.items() if tag.endswith("-shuffle")}
    tiers = classify(controls)
    assert sum(map(len, tiers.values())) == len(controls) == 2
    assert all(row["timing"]["cap_awake_seconds"] == freeze["budgets"]["shuffle_cap"]
               for row in controls.values())
    checkpoint(OUT / "STAGE2_START.json", status="ALL_DECISIONS_VERIFIED_ON_ORIGIN",
               origin_main=remote, decisions=seal["finished"])
    pipeline.bind()
    files = tuple(evaluator_files(intake))
    try:
        for path in files:
            path.chmod(0o600)
        runtime.verify(intake["source_commitment"])
        results = {}
        for tag in intake["tags"]:
            packet = runtime.read(pair(intake["inputs"][tag])[0])
            answer = runtime.read(runtime.at(intake["answer_commitments"][tag]))
            results[tag] = pipeline.grade(decisions[tag]["case"], packet, answer, tag)
        count = sum(row["qualifying"] for row in results.values())
        passing = count >= freeze["acceptance"]["min_plants"] and not tiers["legal_key"]
        checkpoint(OUT / "STAGE2.json", status="PASS_PRACTICE" if passing else "DID_NOT_PASS",
                   qualifying=count, grades=results, shuffles=tiers, decision_commits=seal["finished"])
        misses = [tag for tag, row in results.items() if not row["qualifying"]]
        diagnostics = {}
        for index, tag in enumerate(misses):
            try:
                diagnosis_end = min(runtime.awake() + 425, runtime.awake() + (end - runtime.awake()) / (len(misses) - index))
                diagnostics[tag] = oracle.run(tag, pair(intake["inputs"][tag]),
                                              runtime.at(intake["answer_commitments"][tag]),
                                              decisions[tag]["case"], diagnosis_end)
            except (TimeoutError, AssertionError) as exc:
                diagnostics[tag] = {"status": "ORACLE_INCOMPLETE", "error": str(exc)}
            checkpoint(OUT / "ORACLE.json", status="RUNNING", diagnoses=diagnostics)
        checkpoint(OUT / "ORACLE.json", status="COMPLETE", diagnoses=diagnostics)
    finally:
        for path in files:
            path.chmod(0o000)


def main():
    session = int(sys.argv[1])
    assert session in (1, 2)
    setup(session)
    if not solve(session):
        grade()


if __name__ == "__main__":
    main()
