"""Read the four committed W4 answers after all solver decisions reach origin."""
import json
import os
import stat

from hw1772_trial import report_guess
from se1731_panel import checked, confirm_pushed, git
from sp1710_search import ROW_BOUND
from sw1777_integrity import DRAW, FREEZE, INPUTS, OUT, PROTOCOL, ROOT, begin, checkpoint, read, setup
from sw1777_integrity import same_as_commit
from sw1777_panel import result_path
from w83_1758_common import grade, replay


def reveal(spec):
    path = ROOT / spec["path"]
    assert stat.S_IMODE(path.stat().st_mode) == 0 and not os.access(path, os.R_OK), path
    path.chmod(stat.S_IRUSR)
    try:
        checked(spec)
        with path.open("rb") as stream:
            return json.load(stream)
    finally:
        path.chmod(0)


def split(grade_row):
    absent = [int(x) for x, row in grade_row["rows"].items() if row["rank"] is None]
    unselected = [int(x) for x, row in grade_row["rows"].items() if row["rank"] and not row["selected"]]
    wrong = [int(x) for x, row in grade_row["rows"].items() if not row["selected"]]
    return dict(absent=sorted(absent), present_not_selected=sorted(unselected), wrong=sorted(wrong),
                outside_exact_repair_radius=len(wrong) > ROW_BOUND)


def oracle(answer, record, state, proposed, reranked):
    menu = split(proposed)
    modified = split(reranked) if reranked else None
    used = set(map(int, proposed["rows"]))
    seen, complete = set(), []
    for index, start in state["starts"].items():
        rows = read(checked(start["proposal"]))["rankings"]
        included = {x for x in used if answer["T"][x] in rows[x]}
        seen.update(included)
        if included == used:
            complete.append(int(index))

    repair = {}
    for trial in record["phased_trials"]:
        phase = trial["phase"]
        if not phase.startswith("repair") or not trial["output"]:
            continue
        trial_data = read(checked(trial["output"]))
        basis = modified if phase == "repair_v2" and modified is not None else menu
        needed = set(basis["wrong"])
        branches = [event for event in trial_data.get("events", []) if event["arm"] == "exact-row-selection"]
        repair[phase] = dict(status=trial["status"], lower_bound=trial_data.get("lower_bound"),
                             exact_branches=len(branches),
                             branch_verdicts_freeing_all_wrong_rows=[
                                 e["verdict"] for e in branches if needed <= set(e["rows_freed"])])
    working = modified or menu
    if working["absent"]:
        obstruction = "PLANTED_ROW_ABSENT_FROM_ACTIVE_MENU"
    elif working["present_not_selected"]:
        obstruction = "PLANTED_ROW_PRESENT_BUT_NOT_SELECTED"
    else:
        obstruction = "REPAIR_DID_NOT_REACH_QUALIFYING_KEY"
    return dict(obstruction=obstruction, selected=menu, reranked=modified,
                absent_from_all_starts=sorted(used - seen), complete_start_indices=sorted(complete),
                repair=repair, radius=ROW_BOUND, qualifying_repair_returned=False,
                method="Inspect frozen menus and recorded branches only")


def grade_plant(packet, key, answer, record):
    planted = replay(packet, answer, 4)
    proposed = report_guess(packet, read(checked(record["selection"]["proposal"])), answer)
    reranked = None
    for trial in record["phased_trials"]:
        if trial.get("reranked"):
            reranked = report_guess(packet, read(checked(trial["reranked"])), answer)
    certificate = grade(packet, key, answer, 4) if key else None
    qualifies = bool(certificate and certificate["qualifies"])
    used = list(map(int, proposed["rows"]))
    final_rows = None
    if key:
        final_rows = dict(wrong_used_rows=sum(key["T"][x] != answer["T"][x] for x in used),
                          wrong_reset_names=sum(x != y for x, y in zip(key["q"], answer["q"], strict=True)))
    diagnostic = None if qualifies else oracle(answer, record, read(checked(record["state"])), proposed, reranked)
    return dict(status="PASS" if qualifies else "MISS", correct=certificate["correct"] if certificate else None,
                planted_replay=planted, certificate=certificate, proposed=proposed, reranked=reranked,
                missing_planted_used_rows=split(proposed)["absent"], final_key=final_rows, oracle=diagnostic,
                proposal_cpu_seconds=record["proposal_cpu_seconds"], read_cpu_seconds=record["read_cpu_seconds"])


def grade_panel():
    begin("STAGE2")
    assert same_as_commit(INPUTS, DRAW)
    assert same_as_commit(PROTOCOL, FREEZE)
    integrity = read(OUT / "STAGE0.json")
    for spec in (*integrity["verified_code_and_settings"].values(), *integrity["assets"].values()):
        checked(spec)
    protocol, intake = read(PROTOCOL), read(INPUTS)
    order = protocol["order"]
    git("fetch", "origin", "main")
    remote = git("rev-parse", "origin/main").stdout.decode().strip()
    search = read(OUT / "STAGE1.json")
    assert search["status"] == "COMPLETE" and set(search["decisions_pushed"]) == set(order)
    stage_commit = confirm_pushed(OUT / "STAGE1.json", remote)
    records = {}
    for tag in order:
        path = result_path(tag)
        revision = search["decisions_pushed"][tag]
        same_as_commit(path, revision)
        assert confirm_pushed(path, remote) == revision
        record = read(path)
        assert record["decision_locked_before_oracle"] and record["packet_tag"] == tag
        assert record["packet"] == intake["inputs"][tag]["packet"]
        assert record["proposal_signature"] == intake["inputs"][tag]["proposal_signature"]
        assert record["fixed_starts_completed"] == len(protocol["start_order"])
        packet = read(checked(record["packet"]))
        state = read(checked(record["state"]))
        assert state["trials"] == record["phased_trials"] and state["selection"] == record["selection"]
        assert state["finish"]["witness"] == record["witness"]
        key = read(checked(record["witness"])) if record["witness"] else None
        if key:
            physical = replay(packet, key, 4)
            assert all(record["replay"][name] == value for name, value in physical.items())
        records[tag] = record, packet, key

    checkpoint("DECISIONS_PUSHED", status="VERIFIED_REMOTE", remote_main=remote, stage_commit=stage_commit,
               decision_commits=search["decisions_pushed"])
    reveal_receipt = read(OUT / "STAGE2_REVEAL.json")
    if reveal_receipt:
        assert reveal_receipt["stage_commit"] == stage_commit
        assert reveal_receipt["evaluator_commitments"] == intake["evaluator_commitments"]
    else:
        checkpoint("STAGE2_REVEAL", status="READING_COMMITTED_ANSWERS", remote_main=remote,
                   stage_commit=stage_commit, evaluator_commitments=intake["evaluator_commitments"],
                   draw_seeds_parsed=False)
    plants, shuffles = {}, {}
    for tag, (record, packet, key) in records.items():
        if record["shuffle"]:
            status = ("KEY_FOUND" if key else "PROVED_KEYLESS" if record["status"] == "PROVED_KEYLESS"
                      else "UNRESOLVED_KEYLESSNESS")
            shuffles[tag] = dict(status=status, full_reader_allowance=record["full_reader_allowance"],
                                 reader_status=record["status"], key_found=bool(key),
                                 proposal_cpu_seconds=record["proposal_cpu_seconds"],
                                 read_cpu_seconds=record["read_cpu_seconds"])
        else:
            answer = reveal(intake["evaluator_commitments"][tag])
            plants[tag] = grade_plant(packet, key, answer, record)
            checkpoint(f"GRADE_{tag}", **plants[tag])
    rule = protocol["qualification"]
    assert rule["correct_minimum"] == 1007 and rule["replay_messages"] == 9
    qualified = sum(row["status"] == "PASS" for row in plants.values())
    controls = sum(not row["key_found"] and (row["full_reader_allowance"] or row["status"] == "PROVED_KEYLESS")
                   for row in shuffles.values())
    passed = qualified >= rule["plants_required"] and controls == len(shuffles) == 2
    checkpoint("STAGE2", status="PASS" if passed else "FAIL", qualification=rule, qualifying_plants=qualified,
               plants=plants, shuffles=shuffles, eligible_keyless_controls=controls,
               stage_commit=stage_commit, answers_parsed=len(plants), draw_seeds_parsed=False)


if __name__ == "__main__":
    setup()
    grade_panel()
