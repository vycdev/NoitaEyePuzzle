"""Grade the four W4 plants only after the six blinded decisions are pushed."""
from hashlib import sha256
import json
import subprocess
import sys

from ft1578_runtime import verify
from sw1763_panel import (
    ARCHIVE, CAPS, COMMITMENTS, OUT, ROOT, TAGS, configure, git, read,
)


def committed_receipt(commit, path):
    relative = path.relative_to(ROOT)
    if git("show", f"{commit}:{relative}") != path.read_bytes():
        raise ValueError(f"Pushed receipt differs from working tree: {relative}")
    return read(path)


def compare_key(key, answer, used):
    return dict(
        wrong_used_rows=sum(key["T"][x] != answer["T"][x] for x in used),
        used_rows=len(used),
        wrong_reset_names=sum(a != b for a, b in zip(key["q"], answer["q"], strict=True)),
        reset_names=83,
    )


def grade_panel(run, decision_commit):
    from rr1702_solver import pull_rows, reset_witness, used_rows
    from w83_1758_common import grade, replay
    from w83_1758_sat import activate
    from wt1694_solver import stock

    if (OUT / "STAGE2_REVEAL.json").exists():
        raise RuntimeError("This panel has already begun its one reveal")
    assert run.remaining() > run.runtime.RESERVE
    remote = git("ls-remote", "origin", "refs/heads/main").decode().split()[0]
    subprocess.run(["git", "fetch", "origin", "main"], cwd=ROOT, check=True)
    subprocess.run(["git", "merge-base", "--is-ancestor", decision_commit, remote],
                   cwd=ROOT, check=True)
    stage = committed_receipt(decision_commit, OUT / "STAGE1.json")
    assert stage["status"] == "COMPLETE" and set(stage["decided"]) == set(TAGS)
    seal = committed_receipt(COMMITMENTS, ARCHIVE / "SEALED_INPUTS.json")["packets"]
    cases = {}
    for tag in TAGS:
        record = committed_receipt(decision_commit, OUT / f"DECISION_{tag}.json")
        assert record["decision_locked_before_oracle"] and record["packet_tag"] == tag
        assert record["packet"] == seal[tag]["packet"] and record["root"] == seal[tag]["root"]
        for item in (record["proposal_receipt"], *record["phase_receipts"]):
            receipt = ROOT / verify(item)["path"]
            committed_receipt(decision_commit, receipt)
        assert record["starts_completed"] == 16
        key = read(ROOT / verify(record["witness"])["path"]) if record["witness"] else None
        packet = read(ROOT / verify(record["packet"])["path"])
        if key:
            assert replay(packet, key, 4) == record["ciphertext_only_replay"]
        else:
            assert record["status"] in CAPS | {"PROVED_KEYLESS"}
        cases[tag] = record, key, packet

    run.checkpoint("STAGE2_START", status="DECISIONS_PUSHED", decision_commit=decision_commit,
                   remote_main=remote, committed_cases=len(cases))
    run.checkpoint("STAGE2_REVEAL", status="READING_FOUR_COMMITTED_ANSWERS",
                   decision_commit=decision_commit)
    answers = {}
    for tag in TAGS:
        spec = seal[tag].get("evaluator_commitment")
        if spec is None:
            continue
        payload = (ROOT / spec["path"]).read_bytes()
        if len(payload) != spec["bytes"] or sha256(payload).hexdigest() != spec["sha256"]:
            run.checkpoint("STAGE2", status="EVALUATOR_MISMATCH", path=spec["path"],
                           decision_commit=decision_commit)
            return
        answers[tag] = json.loads(payload)
    assert len(answers) == 4

    plants, shuffles = {}, {}
    for tag, (record, key, packet) in cases.items():
        if record["shuffle"]:
            status = "KEY_FOUND" if key else (
                "PROVED_KEYLESS" if record["status"] == "PROVED_KEYLESS" else "CAPPED")
            shuffles[tag] = dict(status=status, engine_status=record["status"],
                                 search_cpu=record["repair_and_ranked_cpu"],
                                 total_worker_cpu=record["total_worker_cpu"])
            continue
        answer = answers[tag]
        planted_replay = replay(packet, answer, 4)
        grade_row = grade(packet, key, answer, 4) if key else None
        case = stock.load_case(ROOT / record["packet"]["path"])
        used = used_rows(case)
        selection = read(ROOT / record["proposal_receipt"]["path"])
        selected = read(ROOT / verify(selection["selection"])["path"])
        for entry in selection["scores"]:
            verify(entry["proposal"])
        proposal = compare_key(selected, answer, used)
        oracle = None
        if not grade_row or not grade_row["qualifies"]:
            trials = [read(ROOT / item["path"]) for item in record["phase_receipts"]]
            oracle = run.oracle(tag, 4, selection, trials, answer)
            with activate(4):
                fixed = reset_witness(case, selected["T"], pull_rows(case, selected["T"]))
            if fixed:
                replay(packet, fixed, 4)
            oracle["selected_rows_with_reset_inferred"] = bool(fixed)
            oracle["repair_returned_qualifying_witness"] = False

        plants[tag] = dict(status="PASS" if grade_row and grade_row["qualifies"] else "MISS",
                           evaluator_commitment=seal[tag]["evaluator_commitment"],
                           planted_replay=planted_replay, certificate=grade_row,
                           correct=grade_row["correct"] if grade_row else None,
                           proposal=proposal, final_key=compare_key(key, answer, used) if key else None,
                           oracle=oracle, search_cpu=record["repair_and_ranked_cpu"],
                           total_worker_cpu=record["total_worker_cpu"])
        run.checkpoint(f"GRADE_{tag}", **plants[tag])

    qualified = sum(row["status"] == "PASS" for row in plants.values())
    passed = qualified >= 3 and all(row["status"] != "KEY_FOUND" for row in shuffles.values())
    run.checkpoint("STAGE2", status="PASS" if passed else "FAIL", decision_commit=decision_commit,
                   plants=plants, shuffles=shuffles, qualifying_plants=qualified,
                   verified_evaluator_hashes=len(answers), letters_required=1007, plant_threshold=3)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Specify the pushed decision commit")
    grade_panel(configure(), sys.argv[1])
