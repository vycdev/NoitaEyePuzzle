"""Grade the six pushed 57-card decisions and audit the submitted menus."""

import argparse
from collections import Counter
from contextlib import contextmanager
from hashlib import sha256
import json
import stat

from ft1578_runtime import ROOT, awake, free_disk, pin, read, verify
import l57_1729_panel as publication
import l57_1729_run as ladder
from nj1606_common import decode, grade, replay
from s57_1738_run import INPUTS, ORDER, OUT, RUN, VAULT, checkpoint, decision_path, load_contract, setup, tag
from sc1409_replay_io import text_hash
from se1736_scores import hidden
from ss1686_moves import prefix_hits, used_rows


@contextmanager
def traverse_evaluator():
    assert stat.S_IMODE(VAULT.stat().st_mode) == 0
    VAULT.chmod(stat.S_IXUSR)
    try:
        yield
    finally:
        VAULT.chmod(0)


def open_committed(spec):
    path = ROOT / spec["path"]
    assert path.parent == VAULT and stat.S_IMODE(path.stat().st_mode) == 0
    path.chmod(stat.S_IRUSR)
    try:
        with path.open("rb") as stream:
            data = stream.read()
    finally:
        path.chmod(0)

    assert len(data) == spec["bytes"] and sha256(data).hexdigest() == spec["sha256"], path
    return json.loads(data)


def counts(packet, proposal):
    # The 1736 physical count is independent of the language table.
    result = hidden(packet, proposal, (Counter(), Counter(), None))
    return {field: result[field] for field in ("hidden_lengths", "hidden_readable_positions", "hidden_total")}


def split(packet, proposal, answer):
    used = sorted({x for body in answer["plaintext"] for x in body[:-1]})
    supplied = used_rows(packet)
    reset_slots = [i for i, (before, after) in enumerate(zip(proposal["q"], answer["q"], strict=True))
                   if before != after]
    rows = []
    for letter in used:
        if proposal["T"][letter] == answer["T"][letter]:
            continue
        menu = proposal["rankings"][letter]
        target = answer["T"][letter]
        rank = menu.index(target) + 1 if target in menu else None
        rows.append(dict(letter=letter, supplied=letter in supplied, v6_rank=rank, menu_size=len(menu)))
    return dict(wrong_reset_names=len(reset_slots), wrong_reset_slots=reset_slots,
                used_rows=len(used), wrong_used_rows=len(rows),
                absent_from_menu=[row for row in rows if row["v6_rank"] is None],
                outside_first_eight=[row for row in rows if row["v6_rank"] is not None and row["v6_rank"] > 8],
                within_first_eight=[row for row in rows if row["v6_rank"] is not None and row["v6_rank"] <= 8])


def materialize(label, intake):
    decision = read(decision_path(label))
    entry = intake["inputs"][tag(label)]
    assert decision["evaluator_opens"] == 0 and (decision["packet"], decision["root"]) == (
        entry["packet"], entry["root"])
    packet = read(ROOT / verify(decision["packet"])["path"])
    proposal = read(ROOT / verify(decision["proposal"])["path"])
    assert prefix_hits(packet, proposal) == proposal["prefix_hits"] == decision["supplied_replay"]
    selection = read(ROOT / verify(decision["selection"])["path"])
    assert (selection["proposal"], selection["first"]) == (decision["proposal"], decision["first"])
    first = read(ROOT / verify(selection["first"])["path"])
    assert first["rankings"] == proposal["rankings"]
    assert all(first["guess"][k] == proposal[k] for k in ("q", "T"))
    key = None
    if decision["certificate"] is not None:
        cert = decision["certificate"]
        key = cert["key"] | {"plaintext": decode(packet, cert["key"])}
        assert replay(packet, key, "L1249") == cert["replay"]
        assert text_hash(key["plaintext"]) == cert["text_sha256"]
        assert decision["status"] == "LEGAL_KEY"
    item = {k: decision[k] for k in ("status", "route", "supplied_replay", "total_cpu_seconds")}
    item["pre_read"] = counts(packet, proposal)
    assert item["pre_read"]["hidden_total"] == 227
    return packet, proposal, key, decision, item


def run(session):
    setup(session)
    free_disk()
    blind_session = OUT / f"SESSION{session}.json"
    sealed = read(blind_session)
    assert sealed["status"] == "ALL_SIX_PUSHED" and sealed["pending"] == []
    assert sealed["evaluator_opens"] == 0 and sealed["evaluator_locked"]
    results = OUT / "GRADE.json"
    if results.exists():
        return publication.publish("Grade the sealed 800-letter 57-card puzzle panel", results)
    publication.confirm(blind_session)
    assert publication.confirm(RUN) == sealed["run_commit"]
    assert set(sealed["decision_commits"]) == set(ORDER)
    _, intake, _ = load_contract()
    cases = {}
    for label in ORDER:
        assert publication.confirm(decision_path(label)) == sealed["decision_commits"][label]
        cases[label] = materialize(label, intake)

    started = OUT / "STAGE2_START.json"
    checkpoint(started, status="ALL_SIX_PUSHED", pre_read_complete=6, evaluator_opens=0,
               decision_commits=sealed["decision_commits"], free_bytes=free_disk())
    plants, shuffles = {}, {}
    with traverse_evaluator():
        checks = open_committed(intake["evaluator_checks"])
        for label, (packet, proposal, key, decision, item) in cases.items():
            assert awake() < ladder.hard_end()
            if label.endswith("-shuffle"):
                shuffle = decision["searches"]["shuffle"]
                assert shuffle["timing"]["cap_awake_seconds"] == 180
                assert shuffle["status"] in {"LEGAL_KEY", "PROVED_KEYLESS", "TIME_CAP"}
                shuffles[label] = item | dict(keyless=key is None, allocated_awake_seconds=180,
                                             search_awake_seconds=shuffle["timing"]["awake_seconds"])
                continue
            answer = open_committed(intake["commitments"][tag(label)])
            assert replay(packet, answer, "L1249") == checks[tag(label)]["physical"]
            assert text_hash(answer["plaintext"]) == checks[tag(label)]["text_sha256"]
            measured = dict(correct=None, total=1027, qualifying=False)
            if key is not None:
                score = grade(packet, answer, key, "L1249")
                assert score["messages"] == 9 and all(score[k] for k in ("forward", "decoded", "reverse"))
                assert len(score["residuals"]) == score["total"] - score["correct"]
                qualifies = score["correct"] >= 1007 and score["ciphertext_equivalent"]
                measured = {k: score[k] for k in (
                    "correct", "total", "hidden_correct", "hidden", "residuals", "ciphertext_equivalent",
                    "messages", "forward", "decoded", "reverse", "text_sha256")}
                measured["qualifying"] = qualifies
            if not measured["qualifying"]:
                item["oracle"] = split(packet, proposal, answer)
            plants[label] = item | dict(grade=measured)
    assert stat.S_IMODE(VAULT.stat().st_mode) == 0
    qualified = sum(row["grade"]["qualifying"] for row in plants.values())
    passed = qualified >= 3 and all(row["keyless"] for row in shuffles.values())
    checkpoint(results, status="PASS" if passed else "MISS", qualifying=qualified,
               plants=plants, shuffles=shuffles, decision_commits=sealed["decision_commits"],
               total_cpu_seconds=round(sum(row[4]["total_cpu_seconds"] for row in cases.values()), 3),
               evaluator_commitments=pin(INPUTS), verified_answer_bytes=4,
               evaluator_checks_verified=True, evaluator_relocked=True,
               oracle_and_pre_read_report_only=True, pre_read_cutoff=None)
    return publication.publish("Grade the sealed 800-letter 57-card puzzle panel", results, started,
                               ROOT / "scripts/s57_1738_grade.py")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--session", type=int, default=1)
    run(parser.parse_args().session)
