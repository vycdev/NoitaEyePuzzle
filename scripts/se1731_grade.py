"""Grade published synthetic decisions and audit the stored proposal menus."""

import stat

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, write
from ji1728_oracle import diagnostics
from nj1606_common import grade, replay
from se1731_panel import INPUTS, OUT, PROTOCOL, WORK, checked, confirm_pushed, git


def session_clock():
    return read(OUT / "SESSION2_START.json") or read(OUT / "START.json")


def remaining():
    start = session_clock()
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def checkpoint(label, **fields):
    start = session_clock()
    row = dict(utc=utc(), awake_seconds=round(awake() - start["start_awake"], 3),
               remaining_awake_seconds=round(remaining(), 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, fields["status"], row["remaining_awake_seconds"], flush=True)


def open_answer(spec):
    path = ROOT / spec["path"]
    assert stat.S_IMODE(path.stat().st_mode) == 0
    path.chmod(stat.S_IRUSR)
    try:
        return read(checked(spec))
    finally:
        path.chmod(0)


def audit(packet, truth, starts, winner):
    chosen = next(row for row in starts if row["index"] == winner)
    supplied_rows = {letter for body in packet["crib"] for letter, nxt in zip(body, body[1:])
                     if letter and nxt is not None}
    used_rows = {letter for body in truth["plaintext"] for letter in body[:-1] if letter}
    assert supplied_rows <= used_rows
    any_rows = set()
    summaries = []
    for row in starts:
        if "hits" not in row:
            continue
        guess = read(checked(row["proposal"]))
        stats = diagnostics(packet, guess, truth)
        assert stats["hits"] == row["hits"]
        stored_rows = {x for x in used_rows if truth["T"][x] in guess["rankings"][x]}
        any_rows.update(stored_rows)
        summaries.append(dict(index=row["index"], replay_gap=chosen["hits"] - row["hits"], **stats,
                              absent_supplied_rows=len(supplied_rows - stored_rows),
                              absent_row_indices=sorted(used_rows - stored_rows)))
    selected = next(row for row in summaries if row["index"] == winner)
    closest = min(summaries, key=lambda r: (r["wrong_rows"] + r["wrong_names"], -r["hits"], r["index"]))
    closest_supplied = min(summaries, key=lambda r: (r["wrong_supplied_rows"] + r["wrong_names"],
                                                    -r["hits"], r["index"]))
    return dict(selected=selected, closest_to_key=closest, closest_to_supplied_key=closest_supplied,
                closest_rule="Minimize wrong rows plus wrong reset names, then maximize replay, then lower index.",
                hidden_only_rows=sorted(used_rows - supplied_rows), absent_in_all_menus=sorted(used_rows - any_rows),
                absent_supplied_in_all_menus=sorted(supplied_rows - any_rows), starts=summaries)


def proposal_scores(decision):
    summary = read(checked(decision["proposal_summary"]))
    eligible = [row for row in summary["starts"] if "hits" in row]
    ordered = sorted(eligible, key=lambda row: (-row["hits"], row["loss"], row["index"]))
    best = ordered[0]
    assert (best["index"], best["hits"], best["loss"]) == tuple(
        decision[key] for key in ("selection_index", "supplied_replay", "archived_loss"))
    assert best == summary["selection"]
    scores = [dict(index=row["index"], replay=row["hits"], gap=best["hits"] - row["hits"],
                   archived_loss=row["loss"]) for row in ordered]
    return summary, scores


def evaluate():
    assert remaining() > 0
    sealed = read(OUT / "STAGE1.json")
    assert sealed["status"] == "SEALED" and sealed["evaluator_answer_reopens"] == 0
    assert not (OUT / "STAGE2.json").exists()
    session = read(OUT / "SESSION.json")
    order = session["order"]
    git("fetch", "origin", "main")
    commits, decisions = {}, {}
    for tag in order:
        path = OUT / f"DECISION_{tag}.json"
        commits[tag] = confirm_pushed(path)
        assert commits[tag] == sealed["decision_commits"][tag]
        decisions[tag] = read(path)
        assert decisions[tag]["evaluator_answer_reopens"] == 0
    intake = read(INPUTS)
    protocol = read(PROTOCOL)
    rule = protocol["qualification"]
    checkpoint("STAGE2_START", status="ALL_DECISIONS_PUSHED", commit_order=order,
               decision_commits=commits, free_bytes=free_disk(), evaluator_answer_reopens=0)
    plants, shuffles, truth_cases = {}, {}, {}
    for tag, decision in decisions.items():
        assert remaining() > 0
        assert intake["inputs"][tag] == {name: decision[name] for name in ("root", "packet")}
        packet = read(checked(decision["packet"]))
        key = read(checked(decision["witness"])) if decision["witness"] else None
        if tag not in intake["evaluator_commitments"]:
            if key is not None:
                replay(packet, key, "L1249")
            shuffles[tag] = dict(status=decision["status"], no_key=key is None,
                                 reading_cpu_seconds=decision["cpu_seconds"],
                                 proposal_cpu_seconds=decision["proposal_cpu_seconds"])
            continue
        truth = open_answer(intake["evaluator_commitments"][tag])
        replay(packet, truth, "L1249")
        truth_cases[tag] = packet, truth
        evaluated = grade(packet, truth, key, "L1249") if key is not None else None
        fields = ("correct", "total", "hidden_correct", "hidden", "residuals", "ciphertext_equivalent",
                  "messages", "forward", "decoded", "reverse", "text_sha256", "legal_distinct_key")
        qualifies = bool(evaluated and evaluated["correct"] >= rule["correct_min"]
                         and evaluated["ciphertext_equivalent"] and evaluated["messages"] == rule["legal_replay_messages"])
        plants[tag] = dict(status=decision["status"], qualifies=qualifies, witness=decision["witness"],
                           grade={k: evaluated[k] for k in fields} if evaluated is not None else None)
    assert len(truth_cases) == rule["plants_total"] and len(shuffles) == 2
    qualified = sum(row["qualifies"] for row in plants.values())
    passed = qualified >= rule["plants_min"] and all(row["no_key"] for row in shuffles.values())
    result = "PASS" if passed else "DID_NOT_PASS"
    checkpoint("STAGE2", status=result, qualifies=qualified, plants=plants, shuffles=shuffles,
               decision_commits=commits, evaluator_answer_reopens=len(truth_cases), answers_relocked=True,
               previous_sealed_supplied=960, sealed_supplied=900 if passed else 960,
               proposal_cpu_seconds=sum(row["proposal_cpu_seconds"] for row in decisions.values()),
               reading_cpu_seconds=sum(row["cpu_seconds"] for row in decisions.values()),
               total_cpu_seconds=sum(row["proposal_cpu_seconds"] + row["cpu_seconds"] for row in decisions.values()))

    assert remaining() > 0
    checkpoint("STAGE3_START", status="RUNNING", grades=pin(OUT / "STAGE2.json"), free_bytes=free_disk())
    coverage = {}
    for tag, (packet, truth) in truth_cases.items():
        decision = decisions[tag]
        summary, scores = proposal_scores(decision)
        coverage[tag] = dict(scores=scores, selected_index=decision["selection_index"],
                             coverage=audit(packet, truth, summary["starts"], decision["selection_index"]))
    contrasts = {}
    cutoff = protocol["framing"]["supplied_cuts"]
    for tag in shuffles:
        plant = tag[:2] + "0"
        null_decision, plant_decision = decisions[tag], decisions[plant]
        null_packet = read(checked(null_decision["packet"]))
        plant_packet = truth_cases[plant][0]
        same_prefix = all(left[:k] == right[:k] for left, right, k in
                          zip(null_packet["ciphertext"], plant_packet["ciphertext"], cutoff, strict=True))
        _, scores = proposal_scores(null_decision)
        plant_score = plant_decision["supplied_replay"]
        null_score = null_decision["supplied_replay"]
        contrasts[tag] = dict(plant=plant, same_supplied_ciphertext=same_prefix,
                              same_root_hash=null_decision["root"]["sha256"] == plant_decision["root"]["sha256"],
                              plant_replay=plant_score, shuffle_replay=null_score, gap=null_score - plant_score,
                              selection_index=null_decision["selection_index"], scores=scores)
    checkpoint("STAGE3", status="COMPLETE", plants=coverage, shuffles=contrasts,
               miss_cases=[tag for tag, row in plants.items() if not row["qualifies"]],
               new_solver_runs=0)


if __name__ == "__main__":
    environment(WORK / "tmp")
    evaluate()
