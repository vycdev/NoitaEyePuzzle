"""Continue the frozen 43-card panel with the declared futility boundary."""

import os
from shlex import join
import sys

import bk1726_runtime as rt
from bk1726_sealed import ORDER, locked, path
from bk1730_preflight import FREEZE, INPUTS, evaluator_metadata
from bk1730_session import admission, verify_continuation, write_decision
import ld1719_pipeline as pipeline
import ld1719_runtime as frozen
from ld1719_run import pair
from s4_1724_run import on_origin, origin, solve_plant, summarize

SHUFFLES = ("en0-shuffle", "fi0-shuffle")
HOLDOUTS = ("en1", "fi1")
AMENDMENT = path("STAGE1_S3_FUTILITY_RULE")
FUTILITY = path("FUTILITY")


def verify_publication(paths):
    remote = origin()
    if frozen.git("cat-file", "-e", remote, check=False).returncode:
        frozen.git("fetch", "origin", "main")
    for revision, file in paths:
        assert on_origin(revision, remote), (revision, remote)
        frozen.match_commit(revision, file)
    return remote


def revision_for(file):
    return frozen.git("log", "-1", "--format=%H", "--", file).stdout.decode().strip()


def continuation(session, protocol, intake):
    if session == 3:
        return verify_continuation(session, protocol, intake)
    file = path(f"SESSION{session - 1}")
    prior = rt.read(file)
    assert prior["status"] == "UNOPENED_CONTINUATION" and prior["evaluator_locked"]
    assert prior["inputs_commit"] == INPUTS and prior["freeze_commit"] == FREEZE
    assert prior["tags"] == protocol["tags"] and tuple(prior["order"]) == ORDER
    order = tuple(label for label in ORDER if label not in prior["held_out"])
    split = len(prior["finished"])
    assert set(prior["finished"]) == set(order[:split]) and prior["remaining"] == list(order[split:])
    remote = verify_publication([(revision_for(file), file), (FREEZE, path("FREEZE")),
                                 (INPUTS, path("SEALED_INPUTS")),
                                 *((revision, path(protocol["tags"][label]))
                                   for label, revision in prior["finished"].items())])
    for spec in (*prior["progress"], *protocol["pipeline_dependencies"],
                 *protocol["pipeline_assets"].values(), protocol["memory_guard"],
                 *protocol["controller_dependencies"], *protocol["wrappers"], protocol["pipeline"],
                 rt.read(path("STAGE0_S3"))["guard_binary"]):
        rt.verify(spec)
    return prior, remote, evaluator_metadata(intake, rt.read(path("SESSION1")))


def declare_rule(prior):
    rt.checkpoint(
        "STAGE1_S3_FUTILITY_RULE", status="DECLARED_BEFORE_FI0", initial_finished=prior["finished"],
        order=ORDER, inputs_commit=INPUTS, freeze_commit=FREEZE, minimum_qualifying=3, total_plants=4,
        trigger="The published FI0 decision has no legal key, joining the published EN0 miss.",
        maximum_qualifying_after_trigger=2, nulls_still_required=SHUFFLES, shuffle_cap_awake_seconds=480,
        holdouts=HOLDOUTS, rule_scope="The amendment can only stop a panel that cannot pass.",
        reveal="Only run plants after their decisions, both controls and the session checkpoint are pushed.",
    )
    revision = frozen.publish([AMENDMENT], "Declare 43-card practice futility stop before FI0")
    verify_publication([(revision, AMENDMENT)])
    return revision


def declare_trigger(protocol, intake, finished, rule):
    assert finished.keys() == {"en0", "fi0"} and not FUTILITY.exists()
    tags = protocol["tags"]
    held_out = {}
    for label in HOLDOUTS:
        tag = tags[label]
        assert not path(tag).exists() and not (rt.WORK / f"{tag}.progress.json").exists()
        held_out[label] = dict(input=intake["inputs"][tag], answer_commitment=intake["answer_commitments"][tag],
                               solver_launched=False, answer_opened=False)
    locked(intake)
    rt.checkpoint("FUTILITY", status="TRIGGERED", rule_commit=rule, finished=finished,
                  minimum_qualifying=3, maximum_qualifying=2, holdouts=held_out,
                  holdout_use="Fresh 43-card plants with 720 supplied letters for a changed candidate menu.",
                  shuffle_order=SHUFFLES, shuffle_cap_awake_seconds=480)
    return frozen.publish([FUTILITY], "Seal the 43-card practice futility decision")


def run_item(label, protocol, intake, caps, search_end, session):
    tags = protocol["tags"]
    tag = tags[label]
    target = path(tag)
    progress = rt.WORK / f"{tag}.progress.json"
    state = rt.read(progress) or {}
    case_pair = pair(intake["inputs"][tag])
    if target.exists():
        # A retry can finish a publication that was interrupted after the local decision.
        assert rt.read(target)["case"] == state
        local = revision_for(target)
        if local:
            frozen.match_commit(local, target)
    else:
        if label in SHUFFLES:
            match = label.removesuffix("-shuffle")
            plant = rt.read(path(tags[match]))["case"]
            first = plant.get("original_selection", plant["selection"])
            plant_pair = pair(intake["inputs"][tags[match]])
            state = pipeline.solve_shuffle(tags[match], case_pair, first, caps, plant_pair, search_end)
            assert state["timing"]["cap_awake_seconds"] == caps["shuffle_cap"]
            state["matched_selection"] = {field: first[field] for field in ("first", "prefix_hits")}
            rt.write(progress, state)
        else:
            solve_plant(tag, case_pair, state, lambda: rt.write(progress, state),
                        pipeline, caps, protocol["reranker_awake_seconds"], search_end)
        locked(intake)
        summary = summarize(tag, state, rt.read(case_pair[0]))
        write_decision(tag, label=label, input=intake["inputs"][tag], input_commit=INPUTS,
                       session=session, case=state, **summary)
    revision = frozen.publish([target], f"Seal the 720-letter practice decision for {label}")
    summary = rt.read(target)
    print(label, summary["status"], summary["route"], summary["cpu_seconds"], revision, flush=True)
    return revision


def solve(session, protocol, intake, prior, caps, rule):
    search_end = frozen.hard_end() - rt.RESERVE
    assert rt.awake() < search_end
    os.environ["BK1726_CLOSED"] = str(frozen.EVALUATOR)
    finished = dict(prior["finished"])
    tags = protocol["tags"]
    futility = revision_for(FUTILITY) if FUTILITY.exists() else None
    if futility:
        verify_publication([(futility, FUTILITY)])
    elif "fi0" in finished and rt.read(path(tags["fi0"]))["status"] == "NO_KEY":
        if FUTILITY.exists():
            futility = frozen.publish([FUTILITY], "Seal the 43-card practice futility decision")
        else:
            futility = declare_trigger(protocol, intake, finished, rule)
    checks = []
    start, admission_receipt = f"STAGE1_S{session}_START", f"STAGE1_S{session}_ADMISSION"
    rt.checkpoint(start, status="RUNNING", order=ORDER, reserve_awake_seconds=rt.RESERVE,
                  search_end_awake=search_end, free_bytes=rt.free_disk(), rule_commit=rule,
                  admission="Full remaining initial allocations plus launch margins. Every conditional "
                            "reranked arm also requires its full frozen allocation before launch.")
    reason = None
    for label in ORDER:
        if label in finished or (futility and label in HOLDOUTS):
            continue
        try:
            rt.free_disk()
            locked(intake)
            tag = tags[label]
            progress = rt.WORK / f"{tag}.progress.json"
            need = (0 if path(tag).exists() else
                    admission(rt.read(progress) or {}, protocol, label in SHUFFLES))
            available = search_end - rt.awake()
            checks.append(dict(label=label, utc=rt.utc(), available_before_reserve=round(available, 3),
                               full_admission_awake_seconds=need, admitted=available >= need))
            rt.checkpoint(admission_receipt, status="RUNNING", checks=checks, finished=finished)
            if available < need:
                reason = (f"{label} needs {need:.0f} awake seconds including launch margins. "
                          f"{available:.1f} remain before the {rt.RESERVE:,}-second reserve.")
                break
            finished[label] = run_item(label, protocol, intake, caps, search_end, session)
            if label == "fi0" and rt.read(path(tag))["status"] == "NO_KEY":
                futility = declare_trigger(protocol, intake, finished, rule)
                print("Futility pushed", futility, flush=True)
        except (TimeoutError, OSError, RuntimeError, AssertionError) as exc:
            reason = f"{label}: {type(exc).__name__}: {exc}"
            break

    held_out = list(HOLDOUTS) if futility else []
    remaining = [label for label in ORDER if label not in finished and label not in held_out]
    pending = [rt.pin(file) for label in remaining
               if (file := rt.WORK / f"{tags[label]}.progress.json").exists()]
    evidence = evaluator_metadata(intake, rt.read(path("SESSION1")))
    status = "UNOPENED_CONTINUATION" if remaining or reason else (
        "FUTILITY_DECISIONS_PUSHED" if futility else "ALL_DECISIONS_PUSHED")
    rt.checkpoint(admission_receipt, status=status, checks=checks, finished=finished,
                  evaluator_metadata=evidence)
    seal_name = f"SESSION{session}"
    rt.checkpoint(seal_name, status=status, finished=finished, remaining=remaining, reason=reason,
                  inputs_commit=INPUTS, freeze_commit=FREEZE, order=ORDER, tags=tags, progress=pending,
                  evaluator_locked=True, held_out=held_out, futility_rule_commit=rule, futility_commit=futility,
                  resume=(join([sys.executable, "-B", "scripts/bk1733_session.py", "resume", str(session + 1)])
                          if status == "UNOPENED_CONTINUATION" else None))
    frozen.publish([path(seal_name), path(start), path(admission_receipt), frozen.START,
                    path(f"STAGE0_S{session}"), rt.ROOT / "scripts/bk1733_preflight.py",
                    rt.ROOT / "scripts/bk1733_session.py"],
                   f"Checkpoint the sealed 720-letter practice panel after session {session}")


def main(session):
    start = path(f"STAGE0_S{session}_START")
    if session == 3:
        rt.setup(start)
        assert rt.read(path("STAGE0_S3"))["status"] == "PASS"
    else:
        rt.initialize(rt.utc(), start)
    protocol, intake = map(rt.read, (path("FREEZE"), path("SEALED_INPUTS")))
    caps = rt.bind()
    assert caps == protocol["budgets"]
    prior, remote, metadata = continuation(session, protocol, intake)
    if session > 3:
        rt.checkpoint(f"STAGE0_S{session}", status="CONTINUATION_VERIFIED", origin_main=remote,
                      evaluator_metadata=metadata)
    if AMENDMENT.exists():
        rule = revision_for(AMENDMENT)
        verify_publication([(rule, AMENDMENT)])
    else:
        assert session == 3
        rule = declare_rule(prior)
    solve(session, protocol, intake, prior, caps, rule)


if __name__ == "__main__":
    assert sys.argv[1] == "resume"
    main(int(sys.argv[2]))
