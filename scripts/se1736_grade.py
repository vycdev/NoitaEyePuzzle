"""Grade the six pushed synthetic decisions and audit the selected v4 misses."""

from ctypes import byref, c_int

from ft1578_runtime import ROOT, environment, free_disk, pin, read
from ji1728_precheck import ARCHIVE
from nj1606_common import grade, replay
from se1731_grade import open_answer, proposal_scores
from se1731_panel import DEFAULT_ORDER, INPUTS, OUT, PROTOCOL, WORK, checked, confirm_pushed, git, publish
from se1736_session import checkpoint, remaining
from ss1686_moves import used_rows


def decision(tag):
    return read(OUT / f"DECISION_{tag}.json")


def selection(tag):
    sealed = decision(tag)
    return proposal_scores(sealed)[0]["selection"]


def pair(tag):
    sealed = decision(tag)
    return tuple(checked(sealed[k]) for k in ("packet", "root"))


def assess(packet, answer, key):
    result = grade(packet, answer, key, "L1249")
    rule = read(PROTOCOL)["qualification"]
    assert len(result["residuals"]) == result["total"] - result["correct"]
    assert result["forward"] and result["decoded"] and result["reverse"]
    qualifies = (result["correct"] >= rule["correct_min"] and result["ciphertext_equivalent"]
                 and result["messages"] == rule["legal_replay_messages"])
    fields = ("correct", "total", "hidden_correct", "hidden", "residuals", "ciphertext_equivalent",
              "messages", "forward", "decoded", "reverse", "text_sha256", "legal_distinct_key")
    return {"qualifies": qualifies, **{field: result[field] for field in fields}}


def split(packet, guess, answer, soft):
    import numpy as np


    import wt1694_solver as original
    from ss1686_moves import prefix_hits

    original.BINARY = ARCHIVE / "assets/rank.dylib"
    native = original.NativeRanking().rank
    n, a = packet["n"], packet["a"]
    readers = np.asarray(packet["sites"], dtype=np.intc)
    used = sorted({x for body in answer["plaintext"] for x in body[:-1] if x})
    supplied = used_rows(packet)
    wrong_rows = [x for x in used if guess["T"][x] != answer["T"][x]]
    wrong_names = [i for i, (x, y) in enumerate(zip(guess["q"], answer["q"], strict=True)) if x != y]
    detail = []
    with np.load(soft, allow_pickle=False) as archive:
        for x in wrong_rows:
            target = answer["T"][x]
            stored = guess["rankings"][x]
            stored_rank = stored.index(target) + 1 if target in stored else None
            item = dict(letter=x, supplied=x in supplied, stored_rank=stored_rank, first_eight=target in stored[:8],
                        stored_menu_size=len(stored))
            if stored_rank is None:
                count = c_int()
                rank = native(n, x, readers, a, np.ascontiguousarray(archive["moves"][x]),
                              0, 2, 0, np.asarray(target, dtype=np.intc), np.empty(0, dtype=np.intc), byref(count))
                assert 1 <= rank <= count.value == guess["menu_counts"][x]
                item.update(v4_native_rank=rank, native_menu_size=count.value)
            detail.append(item)
    return dict(supplied_replay=prefix_hits(packet, guess), wrong_reset_slots=wrong_names,
                wrong_used_rows=len(wrong_rows), total_used_rows=len(used),
                wrong_supplied_rows=len(set(wrong_rows) & supplied),
                absent_rows=sum(row["stored_rank"] is None for row in detail),
                rows=detail, v4_rank_definition="One-based frozen native score rank on the selected v4 weight bank. "
                "The actual stored menu separately includes incumbent promotions.")


def run():
    free_disk()
    sealed_path = OUT / "SESSION2.json"
    sealed = read(sealed_path)
    assert sealed["status"] == "SEALED" and sealed["evaluator_answer_reopens"] == 0
    assert not (OUT / "GRADE.json").exists()
    git("fetch", "origin", "main")
    confirm_pushed(sealed_path)
    commits = {}
    intake = read(INPUTS)
    rule = read(PROTOCOL)["qualification"]
    for tag in DEFAULT_ORDER:
        path = OUT / f"DECISION_{tag}.json"
        commits[tag] = confirm_pushed(path)
        receipt = read(path)
        assert commits[tag] == sealed["decision_commits"][tag]
        assert receipt["evaluator_answer_reopens"] == 0
        assert {field: receipt[field] for field in ("packet", "root")} == intake["inputs"][tag]
    checkpoint("GRADE_START", status="ALL_SIX_PUSHED", decision_commits=commits,
               evaluator_answer_reopens=0)

    plants, shuffles = {}, {}
    commitments = intake["evaluator_commitments"]
    for tag in DEFAULT_ORDER:
        assert remaining() > 0
        receipt = decision(tag)
        packet = read(checked(receipt["packet"]))
        witness = receipt["witness"]
        key = read(checked(witness)) if witness else None
        if key is not None:
            replay(packet, key, "L1249")
        timing = dict(proposal_cpu_seconds=receipt["proposal_cpu_seconds"], read_cpu_seconds=receipt["cpu_seconds"])
        item = dict(status=receipt["status"], witness=witness, supplied_replay=receipt["supplied_replay"], **timing)
        if tag not in commitments:
            shuffles[tag] = item | dict(keyless=key is None)
            continue
        answer = open_answer(commitments[tag])
        replay(packet, answer, "L1249")
        graded = assess(packet, answer, key) if key is not None else dict(qualifies=False, correct=None)
        item.update(grade=graded)
        if not graded["qualifies"]:
            chosen = selection(tag)
            item["oracle"] = split(packet, read(checked(chosen["proposal"])), answer, checked(chosen["soft"]))
            assert item["oracle"]["supplied_replay"] == item["supplied_replay"]
        plants[tag] = item
    assert len(plants) == rule["plants_total"] and len(shuffles) == 2
    qualified = sum(item["grade"]["qualifies"] for item in plants.values())
    passed = qualified >= rule["plants_min"] and all(item["keyless"] for item in shuffles.values())
    cases = (*plants.values(), *shuffles.values())
    cpu = {kind: sum(item[kind] for item in cases) for kind in ("proposal_cpu_seconds", "read_cpu_seconds")}
    checkpoint("GRADE", status="PASS" if passed else "DID_NOT_PASS", qualifies=qualified, **cpu,
               total_cpu_seconds=sum(cpu.values()), plants=plants, shuffles=shuffles,
               decision_commits=commits, evaluator_answer_reopens=len(plants), answers_relocked=True,
               previous_sealed_supplied=960, sealed_supplied=900 if passed else 960, protocol=pin(PROTOCOL))
    publish("Grade the sealed 83-card practice panel at 900 letters",
            [ROOT / "scripts/se1736_grade.py", OUT / "GRADE_START.json", OUT / "GRADE.json"])


if __name__ == "__main__":
    environment(WORK / "tmp")
    run()
