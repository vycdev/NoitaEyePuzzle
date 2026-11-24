"""Seal, run and grade the ordered held-out 83-card practice panel."""
from pathlib import Path
import sys

from ft1578_runtime import awake, environment, free_disk, interruptible, pin, read, utc, write
from s83_1739_panel import MATCH, ORDER, PLANTS
from s83_1739_work import proposal_signature
from s83_1749_checks import FREEZE_PATH, OUT, WORK, audit_freeze, checkpoint, deadline
from s83_1749_inputs import sealed_draw
from s83_1749_run import CLOSEOUT_RESERVE, Runner, grade_case, shuffle_grade
from se1731_grade import open_answer
from se1731_panel import checked, confirm_pushed, git, publish
import sh1723_run as frozen


def bracket_receipts():
    path = OUT / "BRACKET.json"
    bracket = read(path)
    commit = confirm_pushed(path)
    if "partial_reader_receipts" in bracket:
        return bracket, commit
    partials = {}
    for rung in bracket["rungs"].values():
        for row in rung["cases"].values():
            if row["status"] != "STAGE_LIMIT_IN_READER":
                continue
            progress = WORK / "workers" / f"{row['case']}.phases.json"
            phases = read(progress)
            if phases:
                partials[row["case"]] = dict(progress=pin(progress), phases=phases,
                                             cpu_seconds=sum(p["timing"]["cpu_seconds"] for p in phases.values()))
    if partials:
        write(path, bracket | {"partial_reader_receipts": partials})
        commit = publish("Record unfinished reader time in the opened bracket", [path])[path.name]
    return read(path), commit


def panel_freeze(bracket, bracket_commit, session):
    assert session == 1 and bracket["r_star"] is not None
    rule, _, _ = audit_freeze()
    protocol_path = OUT / "SEALED_PROTOCOL.json"
    if protocol_path.exists():
        confirm_pushed(protocol_path)
        return read(protocol_path)
    available = deadline() - awake()
    estimates = rule["forecast"]
    planned = (4 * estimates["proposal_elapsed_per_case"] + 6 * estimates["reader_full_elapsed_per_case"]
               + CLOSEOUT_RESERVE)
    spec = checkpoint("SEALED_PROTOCOL", status="FROZEN_BEFORE_DRAW", bracket_commit=bracket_commit,
                      r_star=bracket["r_star"], frozen_v4w=pin(FREEZE_PATH), order=ORDER,
                      reader=rule["reader"], work_counts=rule["work_counts"], reuse=rule["reuse"],
                      qualification=rule["qualification"], stage2_books=read(OUT / "BRACKET_PROTOCOL.json")["books"],
                      proposal_expected_awake_s=estimates["proposal_elapsed_per_case"],
                      reader_admission_awake_s=estimates["reader_full_elapsed_per_case"],
                      all_caps_expected_awake_s=planned, split_may_be_needed=planned > available,
                      reserve_awake_s=CLOSEOUT_RESERVE, handoff=rule["session_rule"], cutoff_report_only=30,
                      workers=2, solver_scope="Only the current synthetic solver packet and frozen search assets.",
                      script=pin(Path(__file__).resolve()))
    publish(f"Freeze the sealed 83-card {bracket['r_star']}-letter practice panel",
            [protocol_path, Path(__file__).resolve()])
    return spec


def run(session):
    bracket, bracket_commit = bracket_receipts()
    if bracket["r_star"] is None:
        checkpoint("STAGE2", status="SKIPPED_NO_R_STAR", bracket_commit=bracket_commit)
        return
    protocol_path = OUT / "SEALED_PROTOCOL.json"
    if session == 2:
        old = read(OUT / "STAGE2.json")
        assert old["status"] == "HANDOFF" and confirm_pushed(OUT / "STAGE2.json")
        for spec in (*old["pending_proposal_progress"].values(), *old["pending_selected"].values(),
                     *old["pending_interruption_receipts"].values()):
            checked(spec)
        start_path = OUT / "SESSION2_START.json"
        if not start_path.exists():
            write(start_path, dict(start_utc=utc(), start_awake=awake(), hard_awake_seconds=14400,
                                   clock="CLOCK_UPTIME_RAW"))
            publish("Start session two for the sealed 83-card practice panel", [start_path])
        audit_freeze()
    elif not protocol_path.exists():
        panel_freeze(bracket, bracket_commit, session)
    protocol_commit = confirm_pushed(protocol_path)
    protocol = read(protocol_path)
    checked(protocol["script"])
    for spec in read(OUT / "BRACKET_PROTOCOL.json")["scripts"]:
        checked(spec)
    end = deadline(session) - protocol["reserve_awake_s"]
    assert awake() < deadline(session)
    start_name = "STAGE2_START" if session == 1 else "SESSION2_STAGE2_START"
    checkpoint(start_name, session, status="RUNNING", free_bytes=free_disk(),
               protocol_commit=protocol_commit, evaluator_answer_reopens=0)
    intake_path = OUT / "SEALED_INPUTS.json"
    if not intake_path.exists():
        assert session == 1 and awake() < end
        rule = read(OUT / "BRACKET_PROTOCOL.json")
        sealed_draw(rule, bracket, bracket_commit, end)
        publish(f"Seal six {bracket['r_star']}-letter packets and answer commitments", [intake_path])
    intake_commit = confirm_pushed(intake_path)
    intake = read(intake_path)
    assert tuple(intake["order"]) == ORDER and intake["r_star"] == bracket["r_star"]
    locked = intake["answer_commitments"] | {"seeds": intake["private_seed_commitment"]}
    frozen.lock_check(locked)
    runner = Runner(end, session)
    votes = {}
    pending_reason = None
    for tag in ORDER:
        path = OUT / f"DECISION_{tag}.json"
        if path.exists():
            decision = read(path)
            assert decision["prior_case_commits"] == votes and decision["intake_commit"] == intake_commit
            votes[tag] = confirm_pushed(path)
            continue
        assert not any((OUT / f"DECISION_{later}.json").exists() for later in ORDER[ORDER.index(tag)+1:])
        source = MATCH.get(tag)
        specs = intake["inputs"][tag]
        if awake() >= end:
            pending_reason = "Session awake cutoff"
            break
        if source is None:
            prefix = tuple(checked(specs[field]) for field in ("proposal_packet", "root"))
            signature = proposal_signature(prefix)
            assert signature == specs["proposal_signature"]
            if runner.propose(tag, prefix, signature) is None:
                pending_reason = "Session cutoff while running the frozen proposal schedule"
                break
        else:
            assert source in votes
        if awake() + protocol["reader_admission_awake_s"] >= end:
            pending_reason = "The remaining session time did not fit the full frozen reader window"
            break
        result = runner.solve(tag, specs, reuse=source)
        if result is None:
            pending_reason = "Session cutoff in reader after full-window admission"
            break
        assert result["status"] in {"CERTIFIED", "PROVED_KEYLESS", "TIME_CAP", "MEMORY_CAP"}
        frozen.lock_check(locked)
        checkpoint(path.stem, session, **result, prior_case_commits=votes.copy(),
                   intake_commit=intake_commit, evaluator_answer_reopens=0)
        proposal_path = OUT / f"PROPOSALS_{tag}.json"
        votes[tag] = publish(f"Seal the 83-card {bracket['r_star']}-letter {tag} decision",
                             [proposal_path, path])[path.name]
    pending = [tag for tag in ORDER if tag not in votes]
    stage = "STAGE2" if session == 1 else "SESSION2_STAGE2"
    selected = {tag: pin(path) for tag in pending if (path := OUT / f"PROPOSALS_{tag}.json").exists()}
    checkpoint(stage, session, status="HANDOFF" if pending else "ALL_SIX_PUSHED", pending=pending,
               pending_reason=pending_reason, decision_commits=votes, protocol_commit=protocol_commit,
               intake_commit=intake_commit, evaluator_answer_reopens=0, pending_selected=selected,
               pending_proposal_progress={tag: pin(path) for tag in pending if
                                         (path := runner.directory / f"{tag}.starts.json").exists()},
               pending_interruption_receipts={tag: pin(path) for tag in pending if
                                              (path := runner.directory / f"{tag}.interrupted.json").exists()})
    publish("Checkpoint the ordered sealed 83-card practice panel", [OUT / f"{stage}.json",
            OUT / f"{start_name}.json", *(checked(spec) for spec in selected.values())])
    if not pending:
        grade(intake, session)


def grade(intake, session):
    from nj1606_common import replay
    from sc1409_replay_io import text_hash

    assert awake() < deadline(session)
    git("fetch", "origin", "main")
    votes, decisions = {}, {}
    freeze_commit = confirm_pushed(OUT / "SEALED_INPUTS.json")
    locked = intake["answer_commitments"] | {"seeds": intake["private_seed_commitment"]}
    frozen.lock_check(locked)
    for tag in ORDER:
        path = OUT / f"DECISION_{tag}.json"
        commit = confirm_pushed(path)
        row = read(path)
        assert row["prior_case_commits"] == votes and row["intake_commit"] == freeze_commit
        assert row["evaluator_answer_reopens"] == 0
        assert all(row[k] == intake["inputs"][tag][k] for k in ("packet", "root"))
        votes[tag], decisions[tag] = commit, row
    checkpoint("STAGE3_START", session, status="ALL_SIX_DECISIONS_PUSHED", decision_commits=votes,
               free_bytes=free_disk())
    result = {}
    for tag, row in decisions.items():
        assert awake() < deadline(session)
        packet = read(checked(row["packet"]))
        if row["witness"]:
            key = read(checked(row["witness"]))
            physical = replay(packet, key, "L1249") | {"text_sha256": text_hash(key["plaintext"])}
            assert physical == row["replay"]
        if tag in MATCH:
            rating = shuffle_grade(row)
        else:
            answer = open_answer(locked[tag])
            replay(packet, answer, "L1249")
            rating = grade_case(row, answer)
        result[tag] = {field: row[field] for field in ("status", "cpu_seconds", "proposal_cpu_seconds",
                      "pre_read", "selected_start", "supplied_replay", "proposal_reused_from", "witness")}
        result[tag]["grade"] = rating
    frozen.lock_check(locked)
    qualified = sum(result[tag]["grade"]["qualifies"] for tag in PLANTS)
    keyless = sum(result[tag]["grade"]["keyless"] for tag in MATCH)
    valid = all(result[tag]["grade"]["full_budget_or_proof"] for tag in MATCH)
    checkpoint("GRADE", session, status="PASS" if qualified >= 3 and keyless == 2 and valid else "DID_NOT_PASS",
               r_star=intake["r_star"], qualified=qualified, keyless=keyless, full_shuffle_allowances=valid,
               cases=result, decision_commits=votes, evaluator_answer_reopens=4, answers_relocked=True)
    publish("Grade the sealed 83-card practice panel", [OUT / "STAGE3_START.json", OUT / "GRADE.json"])


if __name__ == "__main__":
    environment(WORK / "tmp")
    interruptible()
    run(2 if sys.argv[1:] == ["resume"] else 1)
