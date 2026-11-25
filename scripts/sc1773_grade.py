"""Open the practice answers only after the six decisions are verified on origin."""
from hashlib import sha256
import json
import os
import stat

import cs1767_packets as allocation
import cs1767_run as wrapper
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, write
from nj1606_common import grade as physical_grade, replay
from sc1409_replay_io import text_hash
from sc1773_gate import CLOSEOUT, OUT, WORK, check_clock, checkpoint, deadline, route
from sc1773_packets import CUTS, PROTOCOL, QUALIFICATION
from sc1773_run import decision_path, verify_intake
from s83_1739_panel import MATCH, ORDER, PLANTS
from se1731_panel import checked, confirm_pushed, git, publish
import sh1723_run as frozen

ORACLE_CAP = 600
GRADE = OUT / "GRADE.json"
DIAGNOSTICS = OUT / "DIAGNOSTICS.json"


def read_answer(spec):
    path = ROOT / spec["path"]
    assert stat.S_IMODE(path.stat().st_mode) == 0
    path.chmod(stat.S_IRUSR)
    try:
        with path.open("rb") as stream:
            path.chmod(0)
            raw = stream.read()
    finally:
        path.chmod(0)
    assert (len(raw), sha256(raw).hexdigest()) == (spec["bytes"], spec["sha256"])
    return json.loads(raw)


def true_rows(tag, decision, answer):
    route_dir = WORK / "oracle"
    route_dir.mkdir(exist_ok=True)
    end = min(deadline() - 90, awake() + 2 * ORACLE_CAP)
    if awake() >= end:
        return dict(status="AWAKE_LIMIT", attempted=False)
    inputs = decision["inputs"]
    packet, root = (read(checked(inputs[field])) for field in ("packet", "root"))
    chosen = read(checked(decision["proposal_summary"]))["selection"]
    proposal, soft = (checked(chosen[field]) for field in ("proposal", "soft"))
    rows = answer["T"]
    cards = packet["n"]
    masks = [1 << ((slot + 1) % cards) for move in rows for slot in move]
    domains = root["root_domains"]
    assert all(domain & bit == bit for domain, bit in zip(domains[:len(masks)], masks, strict=True))
    assert not packet["names"] and all(rows[x] == fixed for x, fixed in packet["moves"])
    packet_path, root_path, output = (route_dir / f"{tag}.{kind}.json" for kind in ("packet", "root", "engine"))
    assert not output.exists()
    write(packet_path, packet | {"moves": list(enumerate(rows))})
    write(root_path, root | {"root_domains": masks + domains[len(masks):]})
    worker = frozen.Worker(output.stem + "-true-rows", "engine", ORACLE_CAP,
                           (packet_path, root_path, proposal, soft, output, end, os.getpid()))
    timing = frozen.wait(worker, end)
    raw = read(output) or {}
    status = raw.get("status", "ERROR") if timing["status"] == "FINISHED" else timing["status"]
    result = dict(status=status, attempted=True, timing=timing, supplied_rows=len(rows),
                  supplied_reset_names=0, inputs=list(map(pin, (packet_path, root_path, proposal, soft))),
                  output=pin(output) if output.exists() else None)
    if status == "REPLAY":
        witness = raw["certificate"]["witness"]
        assert rows == witness["T"]
        receipt = physical_grade(packet, answer, witness, "L1249")
        target = route_dir / f"{tag}.witness.json"
        write(target, witness)
        result.update(correct=receipt["correct"], exact_reset=witness["q"] == answer["q"],
                      reencrypted_messages=receipt["messages"], witness=pin(target))
    return result


def grade():
    check_clock()
    git("fetch", "origin", "main")
    intake, intake_commit, locked = verify_intake()
    stage = read(OUT / "STAGE2.json")
    confirm_pushed(OUT / "STAGE2.json")
    assert stage["status"] == "ALL_SIX_PUSHED" and not stage["pending"]
    decisions, votes = {}, {}
    for tag in ORDER:
        path = decision_path(tag)
        row = read(path)
        votes[tag] = confirm_pushed(path)
        assert row["prior_case_commits"] == {k: votes[k] for k in votes if k != tag}
        assert row["intake_commit"] == intake_commit and row["evaluator_answer_reopens"] == 0
        assert row["inputs"] == intake["inputs"][tag]
        decisions[tag] = row
    assert votes == stage["decision_commits"]
    assert read(PROTOCOL)["qualification"] == QUALIFICATION
    assert not GRADE.exists() and not (OUT / "STAGE3_START.json").exists()
    checkpoint("STAGE3_START", status="ALL_SIX_DECISIONS_VERIFIED_ON_ORIGIN", decision_commits=votes,
               evaluator_answer_reopens=0, free_bytes=free_disk())

    cases, answers = {}, {}
    for tag, decision in decisions.items():
        check_clock()
        packet = read(checked(decision["inputs"]["packet"]))
        key = read(checked(decision["witness"])) if decision["witness"] else None
        if key:
            assert (replay(packet, key, "L1249") | {"text_sha256": text_hash(key["plaintext"])}) == decision["replay"]
        row = dict(status=decision["status"], reader_cpu_seconds=decision["cpu_seconds"],
                   proposer_cpu_seconds=decision["proposal_cpu_seconds"], inferred=decision["inputs"]["inferred"],
                   decision_commit=votes[tag])
        if tag in MATCH:
            proof = decision["status"] == "PROVED_KEYLESS"
            cap = decision["status"] == "MEMORY_CAP" or (
                decision["status"] == "TIME_CAP" and decision["cpu_seconds"] >= 1499.95)
            cases[tag] = row | dict(correct=None, has_key=key is not None, proved_keyless=proof,
                                    unresolved=key is None and not proof, qualifies=key is None and (cap or proof))
            continue
        answer = answers[tag] = read_answer(locked[tag])
        replay(packet, answer, "L1249")
        if key is None:
            cases[tag] = row | dict(correct=None, qualifies=False, reencrypted_messages=0)
            continue
        score = physical_grade(packet, answer, key, "L1249")
        qualifies = (score["correct"] >= QUALIFICATION["correct_min"] and score["ciphertext_equivalent"]
                     and score["messages"] == QUALIFICATION["legal_messages"])
        cases[tag] = row | {field: score[field] for field in
            ("correct", "total", "hidden", "hidden_correct", "residuals", "ciphertext_equivalent", "text_sha256")}
        cases[tag].update(qualifies=qualifies, reencrypted_messages=score["messages"])
    frozen.lock_check(locked)
    plants_pass = sum(cases[tag]["qualifies"] for tag in PLANTS)
    controls_pass = sum(cases[tag]["qualifies"] for tag in MATCH)
    passed = plants_pass >= QUALIFICATION["plants_required"] and controls_pass == len(MATCH)
    grade_receipt = checkpoint(GRADE.stem, status="PASS" if passed else "DID_NOT_PASS",
         plants_qualified=plants_pass, controls_qualified=controls_pass, cases=cases, decision_commits=votes,
         qualification=QUALIFICATION, evaluator_answer_reopens=len(answers), private_seeds_opened=False,
         answers_relocked=True)
    grade_commit = publish("Grade the six sealed concentrated 720-letter decisions",
                           [GRADE, OUT / "STAGE3_START.json"])[GRADE.name]

    route()
    wrapper.install_runner()
    report = {}
    for tag in PLANTS:
        check_clock()
        decision, answer = decisions[tag], answers[tag]
        packet = read(checked(decision["inputs"]["packet"]))
        text = answer["plaintext"]
        exposure = {}
        for kind, cuts in CUTS.items():
            effective = allocation.prefix_lengths(allocation.allocate(packet, text, cuts))
            exposure[kind] = dict(raw=allocation.exposure(text, cuts, packet),
                                   effective=allocation.exposure(text, effective, packet),
                                   inferred=sum(effective) - 720, effective_cuts=effective)
        report[tag] = dict(exposure=exposure)
        if not cases[tag]["qualifies"]:
            selected = read(checked(decision["proposal_summary"]))["selection"]
            guess = read(checked(selected["proposal"]))
            used = sorted({x for body in text for x in body[:-1] if x})
            ranks = {x: guess["rankings"][x].index(answer["T"][x]) + 1
                     if answer["T"][x] in guess["rankings"][x] else None for x in used}
            report[tag].update(selected_menu_ranks=ranks, selected_menu_omissions=sum(v is None for v in ranks.values()),
                               true_rows=true_rows(tag, decision, answer))
    complete = all(entry.get("true_rows", {}).get("status") not in
                   ("AWAKE_LIMIT", "SESSION_LIMIT", "ERROR") for entry in report.values())
    checkpoint(DIAGNOSTICS.stem, status="COMPLETE" if complete else "INCOMPLETE", cases=report, report_only=True,
               grade_commit=grade_commit, true_rows_cpu_cap=ORACLE_CAP)
    checkpoint("TRACKED_ROW", status=grade_receipt["status"], solver="frozen v4w with 1767 empty-prefix wrapper",
               cards=83, model="L1249", floor_readers=True, allocation="C", supplied=720,
               inferred={tag: cases[tag]["inferred"] for tag in PLANTS},
               sealed_plants=f"{plants_pass}/4", matched_controls_without_key=f"{controls_pass}/2",
               proposer_starts=19, reader_cpu_seconds=1500, grade_commit=grade_commit, actual_eye_input=False)
    publish("Record the concentrated 720-letter benchmark and row diagnostics",
            [OUT / "TRACKED_ROW.json", DIAGNOSTICS])


if __name__ == "__main__":
    environment(WORK / "tmp")
    interruptible()
    grade()
