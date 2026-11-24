"""Continue the sealed 720-letter practice panel using the published search code."""

from datetime import datetime
import hashlib
import json
import os
from shlex import join
import sys

import bk1726_runtime as rt
from bk1726_sealed import ORDER, classify, files, locked, path
from bk1730_preflight import FREEZE, INPUTS, PREFLIGHT, START, evaluator_metadata
from fl1714_develop import cpu_seconds
import ld1719_oracle as oracle
import ld1719_pipeline as pipeline
import ld1719_runtime as frozen
from ld1719_run import pair
from s4_1724_run import on_origin, origin, solve_plant, summarize


def admission(state, protocol, shuffle):
    caps = protocol["budgets"]
    if shuffle:
        return caps["shuffle_cap"] + 4
    pending = 0
    if "selection" not in state:
        pending += caps["proposal_cap"] * len(protocol["starts"])
    if "primary" not in state:
        pending += caps["primary_plant_cap"]
    elif state["primary"]["status"] not in ("TIME_CAP", "ERROR"):
        return 0
    if "repair" not in state:
        pending += caps["fallback_plant_cap"]
    elif state["repair"]["status"] != "TIME_CAP":
        return 0
    handoff = state.get("selection", {}).get("handoff")
    if handoff is None:
        pending += protocol["reranker_awake_seconds"]
    elif handoff["status"] == "IMPROVED":
        reranked = state.get("v2", {})
        if "primary" not in reranked:
            pending += caps["primary_plant_cap"] + caps["fallback_plant_cap"]
        elif reranked["primary"]["status"] in ("TIME_CAP", "ERROR") and "repair" not in reranked:
            pending += caps["fallback_plant_cap"]
    return pending + 30 if pending else 0


def write_decision(tag, **fields):
    now = rt.awake()
    rt.write(path(tag), dict(utc=rt.utc(), awake_seconds=round(now - rt.read(frozen.START)["start_awake"], 3),
                             remaining_awake_seconds=round(frozen.hard_end() - now, 3), **fields))


def recover_publication(protocol):
    prior = rt.read(path("STAGE1_S2_ADMISSION"))
    assert not prior["finished"] and len(prior["checks"]) == 1
    tag = protocol["tags"]["en0"]
    progress = rt.WORK / f"{tag}.progress.json"
    state = rt.read(progress)
    original = dict(selection=state["original_selection"], primary=state["primary"])
    data = (json.dumps(original, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    assert hashlib.sha256(data).hexdigest() == rt.read(path("SESSION1"))["progress"][0]["sha256"]
    assert admission(state, protocol, False) == 0 and not path(tag).exists()
    last_worker = state["v2"]["repair"]["timing"]
    completed = datetime.fromisoformat(last_worker["finished_utc"])
    recovery = datetime.fromisoformat(rt.utc())
    rt.checkpoint("STAGE1_S2_PLUMBING", status="PUBLICATION_ONLY_RESTART", case_label="en0",
                  error="checkpoint() received label as both the receipt name and a record field.",
                  correction="Write the same decision record without passing its label to the clock helper.",
                  worker_reruns=0, progress=rt.pin(progress), session1_progress_reconstructed=True,
                  charged_case_awake_seconds_since_worker=round((recovery - completed).total_seconds(), 3))
    return prior["checks"]


def solve(protocol, intake, pairs, caps, session, previous=None):
    assert rt.read(PREFLIGHT)["status"] == "PASS"
    assert rt.awake() < frozen.hard_end() - rt.RESERVE
    os.environ["BK1726_CLOSED"] = str(frozen.EVALUATOR)
    evaluator_metadata(intake, rt.read(path("SESSION1")))
    search_end = frozen.hard_end() - rt.RESERVE
    stage_start, stage_admission = f"STAGE1_S{session}_START", f"STAGE1_S{session}_ADMISSION"
    if session == 2 and path(stage_start).exists():
        checks = recover_publication(protocol)
    else:
        rt.checkpoint(stage_start, status="RUNNING", order=ORDER, reserve_awake_seconds=rt.RESERVE,
                      search_end_awake=search_end, free_bytes=rt.free_disk(),
                      admission="Full remaining initial plant allocations and reranker plus 30 seconds, "
                      "or full shuffle allocation plus four seconds. The frozen launcher separately requires "
                      "each conditional reranked arm to fit at its full allocation.")
        checks = []
    finished = dict(previous["finished"]) if previous else {}
    reason = None
    tags = protocol["tags"]
    for label in ORDER:
        if label in finished:
            continue
        tag = tags[label]
        target = path(tag)
        try:
            rt.free_disk()
            locked(intake)
            progress = rt.WORK / f"{tag}.progress.json"
            state = rt.read(progress) or {}
            is_shuffle = label.endswith("-shuffle")
            need = admission(state, protocol, is_shuffle)
            available = search_end - rt.awake()
            checks.append(dict(label=label, utc=rt.utc(), available_before_reserve=round(available, 3),
                               full_admission_awake_seconds=need, admitted=available >= need))
            rt.checkpoint(stage_admission, status="RUNNING", checks=checks, finished=finished)
            if available < need:
                reason = (f"{label} needs {need:.0f} awake seconds including launch margins. "
                          f"{available:.1f} remain before the {rt.RESERVE:,}-second reserve.")
                break
            if is_shuffle:
                match = label.removesuffix("-shuffle")
                case = rt.read(path(tags[match]))["case"]
                first = case.get("original_selection", case["selection"])
                state = pipeline.solve_shuffle(tags[match], pairs[label], first, caps, pairs[match], search_end)
                state["matched_selection"] = {key: first[key] for key in ("first", "prefix_hits")}
                rt.write(progress, state)
            else:
                solve_plant(tag, pairs[label], state, lambda: rt.write(progress, state),
                            pipeline, caps, protocol["reranker_awake_seconds"], search_end)
            locked(intake)
            summary = summarize(tag, state, rt.read(pairs[label][0]))
            write_decision(tag, label=label, input=intake["inputs"][tag], input_commit=INPUTS,
                           session=session, case=state, **summary)
            finished[label] = frozen.publish([target], f"Seal the 720-letter practice decision for {label}")
            print(label, summary["status"], summary["route"], summary["cpu_seconds"],
                  finished[label], flush=True)
        except (TimeoutError, OSError, RuntimeError, AssertionError) as exc:
            reason = f"{label}: {type(exc).__name__}: {exc}"
            break

    remaining = [label for label in ORDER if label not in finished]
    pending = [rt.pin(file) for label in remaining
               if (file := rt.WORK / f"{tags[label]}.progress.json").exists()]
    evidence = evaluator_metadata(intake, rt.read(path("SESSION1")))
    status = "UNOPENED_CONTINUATION" if remaining else "ALL_DECISIONS_PUSHED"
    rt.checkpoint(stage_admission, status=status, checks=checks, finished=finished,
                  evaluator_metadata=evidence)
    seal_name = f"SESSION{session}"
    seal = rt.checkpoint(seal_name, status=status, finished=finished, remaining=remaining, reason=reason,
                         inputs_commit=INPUTS, freeze_commit=FREEZE, order=ORDER, tags=tags,
                         progress=pending, evaluator_locked=True,
                         resume=join([sys.executable, "-B", "scripts/bk1730_session.py", "resume", str(session + 1)]))
    receipts = [path(seal_name), path(stage_start), path(stage_admission), frozen.START]
    if session == 2:
        receipts.append(PREFLIGHT)
        if path("STAGE1_S2_PLUMBING").exists():
            receipts.append(path("STAGE1_S2_PLUMBING"))
    else:
        receipts.append(path(f"STAGE0_S{session}"))
    frozen.publish(receipts,
                   f"Checkpoint the sealed 720-letter practice panel after session {session}")
    return seal


def grade(seal, protocol, intake, pairs, session):
    assert seal["status"] == "ALL_DECISIONS_PUSHED" and not seal["remaining"]
    assert set(seal["finished"]) == set(ORDER)
    rt.free_disk()
    end = frozen.hard_end() - 240
    assert rt.awake() < end
    remote = origin()
    if frozen.git("cat-file", "-e", remote, check=False).returncode:
        frozen.git("fetch", "origin", "main")
    decisions = {}
    for label in ORDER:
        revision, tag = seal["finished"][label], seal["tags"][label]
        assert on_origin(revision, remote), (revision, remote)
        frozen.match_commit(revision, path(tag))
        decisions[label] = rt.read(path(tag))["case"]
    controls = {label: case for label, case in decisions.items() if label.endswith("-shuffle")}
    tiers = classify(controls)
    assert sum(map(len, tiers.values())) == len(controls) == 2
    assert all(case["timing"]["cap_awake_seconds"] == protocol["budgets"]["shuffle_cap"]
               for case in controls.values())
    locked(intake)
    rt.checkpoint(f"STAGE2_S{session}_START", status="ALL_DECISIONS_VERIFIED_ON_ORIGIN", origin_main=remote,
                  decisions=seal["finished"], deadline_awake=end, free_bytes=rt.free_disk())
    os.environ.pop("BK1726_CLOSED", None)
    results, diagnostics = {}, {}
    try:
        for file in files(intake):
            file.chmod(0o600)
        rt.verify(intake["source_commitment"])
        for label in ORDER:
            if label in controls:
                continue
            tag = seal["tags"][label]
            truth = rt.read(frozen.at(intake["answer_commitments"][tag]))
            results[label] = pipeline.grade(decisions[label], rt.read(pairs[label][0]), truth, tag)
        count = sum(row["qualifying"] for row in results.values())
        passed = count >= protocol["acceptance"]["min_plants"] and not tiers["legal_key"]
        rt.checkpoint(f"STAGE2_S{session}_GRADE", status="PASS_PRACTICE" if passed else "DID_NOT_PASS",
                      qualifying=count, grades=results, shuffles=tiers,
                      decisions=seal["finished"], panel_cpu_seconds=cpu_seconds(list(decisions.values())))
        misses = [label for label, row in results.items() if not row["qualifying"]]
        for index, label in enumerate(misses):
            tag = seal["tags"][label]
            try:
                now = rt.awake()
                diagnostic_end = min(now + 425, now + (end - now) / (len(misses) - index))
                diagnostics[label] = oracle.run(tag, pairs[label],
                                                frozen.at(intake["answer_commitments"][tag]),
                                                decisions[label], diagnostic_end)
            except (TimeoutError, AssertionError) as exc:
                comparison = rt.read(rt.output(f"{tag}.comparison"))
                diagnostics[label] = dict(status="ORACLE_INCOMPLETE", reason=str(exc),
                                          comparison=comparison)
            rt.checkpoint(f"STAGE2_S{session}_ORACLE", status="RUNNING", diagnoses=diagnostics)
        status = ("TIME_OR_WORKER_LIMIT" if any(row.get("status") == "ORACLE_INCOMPLETE"
                                                 for row in diagnostics.values()) else "COMPLETE")
        rt.checkpoint(f"STAGE2_S{session}_ORACLE", status=status, diagnoses=diagnostics)
    finally:
        for file in files(intake):
            file.chmod(0o000)
        locked(intake)


def verify_continuation(session, protocol, intake):
    """Check the previous sealed boundary using only receipt and file metadata."""
    prior_path = path(f"SESSION{session - 1}")
    previous = rt.read(prior_path)
    assert previous["status"] == "UNOPENED_CONTINUATION" and previous["evaluator_locked"]
    assert previous["inputs_commit"] == INPUTS and previous["freeze_commit"] == FREEZE
    assert previous["tags"] == protocol["tags"] and tuple(previous["order"]) == ORDER
    split = len(previous["finished"])
    assert set(previous["finished"]) == set(ORDER[:split]) and previous["remaining"] == list(ORDER[split:])
    remote = origin()
    if frozen.git("cat-file", "-e", remote, check=False).returncode:
        frozen.git("fetch", "origin", "main")
    checkpoint = frozen.git("log", "-1", "--format=%H", "--", prior_path).stdout.decode().strip()
    for revision, file in ((FREEZE, path("FREEZE")), (INPUTS, path("SEALED_INPUTS")), (checkpoint, prior_path),
                           *((revision, path(protocol["tags"][label]))
                             for label, revision in previous["finished"].items())):
        assert on_origin(revision, remote), (revision, remote)
        frozen.match_commit(revision, file)
    for spec in (*previous["progress"], *protocol["pipeline_dependencies"], *protocol["pipeline_assets"].values(),
                 protocol["memory_guard"], *protocol["controller_dependencies"], *protocol["wrappers"],
                 protocol["pipeline"], rt.read(PREFLIGHT)["guard_binary"]):
        rt.verify(spec)
    metadata = evaluator_metadata(intake, rt.read(path("SESSION1")))
    return previous, remote, metadata


def main():
    session = 2
    if sys.argv[1:]:
        assert len(sys.argv) == 3 and sys.argv[1] == "resume"
        session = int(sys.argv[2])
        assert session >= 3
        start = path(f"STAGE0_S{session}_START")
        assert not start.exists(), f"Session {session} already has a start receipt"
        rt.initialize(rt.utc(), start)
    else:
        rt.setup(START)
    assert rt.read(PREFLIGHT)["status"] == "PASS"
    protocol, intake = map(rt.read, (path("FREEZE"), path("SEALED_INPUTS")))
    caps = rt.bind()
    assert caps == protocol["budgets"]
    pairs = {label: pair(intake["inputs"][tag]) for label, tag in protocol["tags"].items()}
    previous = None
    if session > 2:
        previous, remote, metadata = verify_continuation(session, protocol, intake)
        rt.checkpoint(f"STAGE0_S{session}", status="CONTINUATION_VERIFIED",
                      previous_session=session - 1, origin_main=remote, evaluator_metadata=metadata)
    seal = solve(protocol, intake, pairs, caps, session, previous)
    if not seal["remaining"]:
        grade(seal, protocol, intake, pairs, session)
        if session > 2:
            frozen.publish([path(f"STAGE2_S{session}_{name}") for name in ("START", "GRADE", "ORACLE")],
                           "Grade the published 720-letter practice panel")


if __name__ == "__main__":
    main()
