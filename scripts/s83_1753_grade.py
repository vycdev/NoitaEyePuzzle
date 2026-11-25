"""Grade six pushed decisions, then replay the synthetic misses with known move rows."""
import hashlib
import json
import os
import stat

from fp1737_propose import configure
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, write
from nj1606_common import replay
from s83_1739_panel import MATCH, ORDER, PLANTS
from s83_1749_checks import OUT, WORK, checkpoint, deadline
from s83_1749_run import shuffle_grade
from s83_1753_session import INTAKE, PROTOCOL, SESSION, STAGE0, STAGE1, commitments, decisions_pushed, require_time
from sc1409_replay_io import text_hash
from se1731_panel import checked, confirm_pushed, git, publish
from se1736_grade import assess, split
import sh1723_run as frozen

GRADE = OUT / "GRADE.json"
TRACKED = OUT / "TRACKED_ROW.json"
DIAGNOSTICS = OUT / "SESSION2_DIAGNOSTICS.json"
ORACLE = WORK / "session2-oracle"
REPLAY_CPU_CAP = 600


def open_once(spec):
    """Verify the committed bytes and parse them from one read, with the path relocked."""
    path = ROOT / spec["path"]
    assert stat.S_IMODE(path.stat().st_mode) == 0
    path.chmod(stat.S_IRUSR)
    try:
        with path.open("rb") as stream:
            path.chmod(0)
            raw = stream.read()
    finally:
        path.chmod(0)
    assert len(raw) == spec["bytes"] and hashlib.sha256(raw).hexdigest() == spec["sha256"]
    return json.loads(raw)


def grade():
    require_time()
    assert read(STAGE0)["status"] == "PASS" and confirm_pushed(STAGE0)
    stage = read(STAGE1)
    assert stage["status"] == "ALL_SIX_PUSHED" and not stage["pending"] and confirm_pushed(STAGE1)
    assert not GRADE.exists() and not (OUT / "STAGE3_START.json").exists()
    git("fetch", "origin", "main")
    intake = read(INTAKE)
    protocol = read(PROTOCOL)
    votes, decisions = decisions_pushed(intake, confirm_pushed(INTAKE), ORDER)
    assert votes == stage["decision_commits"]
    expected = dict(required_correct=1007, required_plants=3, plant_total=4, exact_messages=9,
                    require_both_shuffles_keyless=True)
    assert intake["qualification"] == protocol["qualification"] == expected
    locked = commitments(intake)
    frozen.lock_check(locked)
    checkpoint("STAGE3_START", SESSION, status="ALL_SIX_DECISIONS_PUSHED", decision_commits=votes,
               evaluator_answer_reopens=0, free_bytes=free_disk())

    answers, cases = {}, {}
    for tag, row in decisions.items():
        require_time()
        packet = read(checked(row["packet"]))
        key = None
        if row["witness"]:
            key = read(checked(row["witness"]))
            physical = replay(packet, key, "L1249") | {"text_sha256": text_hash(key["plaintext"])}
            assert physical == row["replay"], tag
        if tag in MATCH:
            result = shuffle_grade(row)
        else:
            answer = answers[tag] = open_once(locked[tag])
            replay(packet, answer, "L1249")
            result = assess(packet, answer, key) if key else dict(qualifies=False, correct=None)
            if key:
                qualifies = (result["correct"] >= expected["required_correct"]
                             and result["messages"] == expected["exact_messages"]
                             and result["ciphertext_equivalent"])
                assert qualifies == result["qualifies"] and result["total"] == 1027
        cases[tag] = {field: row[field] for field in ("status", "cpu_seconds", "proposal_cpu_seconds",
                      "pre_read", "selected_start", "supplied_replay", "proposal_reused_from", "witness")}
        cases[tag]["grade"] = result

    frozen.lock_check(locked)
    qualified = sum(cases[tag]["grade"]["qualifies"] for tag in PLANTS)
    keyless = sum(cases[tag]["grade"]["keyless"] for tag in MATCH)
    full_controls = all(cases[tag]["grade"]["full_budget_or_proof"] for tag in MATCH)
    passed = qualified >= expected["required_plants"] and keyless == len(MATCH) and full_controls
    result = checkpoint("GRADE", SESSION, status="PASS" if passed else "DID_NOT_PASS",
                        r_star=720, qualified=qualified, keyless=keyless, full_shuffle_allowances=full_controls,
                        cases=cases, decision_commits=votes, qualification=expected,
                        evaluator_answer_reopens=len(answers), answers_relocked=True, private_seed_opened=False)
    grade_commit = publish("Grade all six decisions in the sealed 720-letter panel",
                           [OUT / "STAGE3_START.json", GRADE])[GRADE.name]
    prior = read(TRACKED)
    assert prior["sealed_supplied_letters"] == 840
    checkpoint(TRACKED.stem, SESSION, status="UPDATED" if passed else "UNCHANGED",
               model="L1249", cards=83, floor_readers=True, geometry="Synthetic Eye geometry",
               hidden_key=True, sealed_supplied_letters=720 if passed else 840,
               prior_sealed_supplied_letters=840, r_star=720, qualification=qualified, keyless=keyless,
               read_cpu_limit=1500, work="Frozen 19-start v4w work counts", actual_eye_input=False,
               grade_commit=grade_commit)
    publish("Record the graded 83-card practice benchmark", [TRACKED])
    return result, decisions, answers


def miss_split(row, truth):
    packet = read(checked(row["packet"]))
    selected = read(checked(row["proposal_summary"]))["selection"]
    guess = read(checked(selected["proposal"]))
    detail = split(packet, guess, truth, checked(selected["soft"]))
    used = sorted({x for body in truth["plaintext"] for x in body[:-1] if x})
    return detail | dict(wrong_reset_names=len(detail["wrong_reset_slots"]), all_used_planted_menu_ranks={
        x: guess["rankings"][x].index(truth["T"][x]) + 1 if truth["T"][x] in guess["rankings"][x] else None
        for x in used})


def oracle_replay(tag, row, truth, end):
    """Run just the frozen ranked engine, with every true move row fixed."""
    if awake() >= end:
        return dict(status="AWAKE_LIMIT", attempted=False, cpu_cap_seconds=REPLAY_CPU_CAP)
    packet, root = (read(checked(row[k])) for k in ("packet", "root"))
    chosen = read(checked(row["proposal_summary"]))["selection"]
    proposal, soft = (checked(chosen[k]) for k in ("proposal", "soft"))
    rows = truth["T"]
    cards, alphabet = packet["n"], packet["a"]
    assert not packet["names"] and len(rows) == alphabet
    assert all(rows[x] == fixed for x, fixed in packet["moves"])
    masks = [1 << ((slot + 1) % cards) for move in rows for slot in move]
    originals = root["root_domains"][:alphabet * cards]
    assert all(old & mask == mask for old, mask in zip(originals, masks, strict=True))
    packet_path, root_path, output = (ORACLE / f"{tag}.{kind}.json" for kind in ("packet", "root", "engine"))
    assert not output.exists() and not (ORACLE / f"{tag}.admitted.json").exists()
    write(packet_path, packet | {"moves": list(enumerate(rows))})
    fixed_root = root | {"root_domains": masks + root["root_domains"][len(masks):]}
    write(root_path, fixed_root)

    horizon = min(end, awake() + 2 * REPLAY_CPU_CAP)
    inputs = dict(packet=pin(packet_path), root=pin(root_path), proposal=pin(proposal))
    write(ORACLE / f"{tag}.admitted.json", inputs)
    worker = frozen.Worker(output.stem, "engine", REPLAY_CPU_CAP,
                           (packet_path, root_path, proposal, soft, output, horizon, os.getpid()))
    timing = frozen.wait(worker, horizon)
    raw = read(output) or {}
    status = timing["status"] if timing["status"] != "FINISHED" else raw.get("status", "ERROR")
    result = dict(status=status, attempted=True, cpu_cap_seconds=REPLAY_CPU_CAP, timing=timing,
                  inputs=inputs, output=pin(output) if output.exists() else None,
                  supplied_move_rows=len(rows), supplied_reset_names=0, qualifies=False)
    if status == "REPLAY":
        witness = raw["certificate"]["witness"]
        assert witness["T"] == rows
        physical = replay(packet, witness, "L1249")
        assert physical == raw["physical"]
        correct = sum(actual == planted for a, b in zip(witness["plaintext"], truth["plaintext"], strict=True)
                      for actual, planted in zip(a, b, strict=True))
        path = ORACLE / f"{tag}.witness.json"
        write(path, witness)
        result.update(witness=pin(path), physical=physical, correct=correct, total=1027,
                      qualifies=correct >= 1007, exact_reset=witness["q"] == truth["q"])
    return result


def pre_reads(bracket, cases):
    rows = {}
    for row in (r for rung in bracket["rung_order"] for r in bracket["rungs"][str(rung)]["cases"].values()):
        rows[row["case"]] = row
    shuffle = bracket["shuffle"]
    rows[shuffle["case"]] = shuffle
    rows.update(cases)
    assert len(rows) == 11
    table = {}
    for tag, row in rows.items():
        control = "shuffle" in tag
        grade = row["grade"]
        qualifies = grade.get("qualifies", False)
        status = ("KEYLESS" if grade["keyless"] else "KEY_FOUND") if control else (
            "READ" if qualifies else "MISS")
        count = row["pre_read"]["hidden_positions"]
        at_cutoff = count >= 30
        assert row["pre_read"]["plant_like"] == at_cutoff
        table[tag] = dict(outcome=status, status=row["status"], hidden_positions=count,
                          hidden_total=row["pre_read"]["hidden_total"], at_cutoff=at_cutoff,
                          predicts_read_correctly=at_cutoff == qualifies)
    return table


def diagnose(result, decisions, answers):
    require_time()
    assert confirm_pushed(GRADE) and read(TRACKED)["grade_commit"] == confirm_pushed(GRADE)
    confirm_pushed(TRACKED)
    path = OUT / "SESSION2_DIAGNOSTICS_START.json"
    checkpoint(path.stem, SESSION, status="RUNNING", grade_commit=confirm_pushed(GRADE),
               reader_cpu_cap=REPLAY_CPU_CAP, report_only=True)
    cutoff = read(PROTOCOL)["cutoff_report_only"]
    assert cutoff == 30
    bracket = read(OUT / "BRACKET.json")
    opened = read(OUT / "OPENED_INPUTS.json")
    misses = {}
    for rung in bracket["rung_order"]:
        for row in bracket["rungs"][str(rung)]["cases"].values():
            if not row["grade"]["qualifies"]:
                tag = row["case"]
                answer = opened["answers"][tag[:7]]
                misses[tag] = (row, read(checked(answer)))
    for tag in PLANTS:
        rating = result["cases"][tag]["grade"]
        if not rating["qualifies"]:
            misses[tag] = (decisions[tag], answers[tag])

    table = pre_reads(bracket, result["cases"])
    mismatches = [tag for tag, row in table.items() if not row["predicts_read_correctly"]]
    reports = {}
    end = deadline(SESSION) - 420
    ORACLE.mkdir(exist_ok=True)
    configure(ORACLE)
    for tag, (row, truth) in misses.items():
        detail = miss_split(row, truth)
        reuse = oracle_replay(tag, row, truth, end)
        reports[tag] = dict(oracle=detail, true_row_reader=reuse, original_reader_status=row["status"])
        print(tag, reuse["status"], reuse.get("correct"), reuse.get("timing", {}).get("cpu_seconds"), flush=True)
        write(ORACLE / "progress.json", reports)
    status = "COMPLETE" if all(r["true_row_reader"]["attempted"] and
                               r["true_row_reader"]["status"] not in {"SESSION_LIMIT", "ERROR"}
                               for r in reports.values()) else "INCOMPLETE"
    checkpoint(DIAGNOSTICS.stem, SESSION, status=status, misses=reports, pre_read_cutoff=cutoff,
               case_order=list(table), pre_reads=table, cutoff_separated_all=not mismatches,
               cutoff_mismatches=mismatches, sealed_cutoff_separated_all=not (set(mismatches) & set(ORDER)),
               oracle_method="One frozen ranked-engine phase per miss. The planted move rows are hard inputs, "
                             "the reset names are unknown, and the original ciphertext and supplied letters are unchanged.",
               report_only=True)
    publish("Record report-only diagnostics for the 83-card practice misses", [path, DIAGNOSTICS])


if __name__ == "__main__":
    environment(WORK / "tmp")
    interruptible()
    diagnose(*grade())
