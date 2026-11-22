"""Recheck the published Finnish 840-letter witness under the frozen selector."""

import json
from math import isclose

from fm1577_common import decrypt, replay
from rung1631_run import CUTS, OUT, PREVIOUS, WORK, Experiment, pin, read, stock, verify, watchdog, write
from sc1409_replay_io import text_hash


def expand(compact, packet):
    n = packet["n"]
    assert len(compact["displaced_rows"]) == packet["a"]
    rows = []
    for edits in compact["displaced_rows"]:
        row = list(range(n))
        for site, old in edits:
            row[site] = old
        rows.append(row)
    q = compact["reset"]
    text = decrypt(packet["ciphertext"], q, rows, packet["sites"])
    assert text is not None
    key = dict(q=q, T=rows, plaintext=text)
    assert replay(packet, key, "W4") == 9
    return key


def archive(experiment):
    experiment.begin("ARCHIVE_840", 70)
    rule = read(OUT / "RULE_FREEZE.json")
    for spec in (*rule["scripts"], *rule["language_assets"], rule["guards"], rule["plan"]):
        verify(spec)
    assert all((OUT / f"{stage}_SEAL.json").exists() and (OUT / f"{stage}.json").exists()
               for stage in ("PILOT", "CONFIRM"))
    frozen = read(PREVIOUS / "FREEZE.json")
    data = frozen["inputs"]["FI1"]
    assert frozen["cuts"] == list(CUTS)
    path = verify(data["plant"], "generated/rung1624/inputs/FI1.json")
    crop = verify(data["prefix"], "generated/rung1624/inputs/FI1-prefix.json")
    null = verify(data["shuffle"], "generated/rung1624/inputs/FI1-shuffle.json")
    packet = read(path)
    crop_bytes = crop.read_bytes()
    for full in (packet, read(null)):
        candidate = stock.prefix_packet(full)
        assert (json.dumps(candidate, indent=2) + "\n").encode() == crop_bytes

    archive_case = read(PREVIOUS / "CASE_FI1.json")
    archived_prefix = read(PREVIOUS / "PREFIX_FI1.json")
    archived_seal = read(PREVIOUS / "SEAL_FI1.json")
    assert archive_case["status"] == "SELECTOR_ABSTAINED"
    assert archive_case["legal_endings"] == len(archived_seal["pool"]) == 1
    assert archived_seal["selected"] is None and archive_case["rule"] == "abstain"
    key = expand(archived_seal["highest_ranked"], packet)
    prefix_key = expand(archived_prefix["key"], read(crop))
    assert (key["q"], key["T"]) == (prefix_key["q"], prefix_key["T"])
    assert all(head == body[:cut] for head, body, cut in
               zip(prefix_key["plaintext"], key["plaintext"], CUTS, strict=True))
    archived_row = archived_seal["pool"][0]
    assert archived_row["text_sha256"] == text_hash(key["plaintext"])
    pool = WORK / "eval/archive-840-pool.json"
    write(pool, [key])
    request = WORK / "eval/archive-840-select.json"
    write(request, [dict(id="FI1-840", packet=pin(path), candidates=pin(pool), language="fi")])
    run, selected = experiment.timed("archive-840-select", 30, "rung1631_panels.py",
                                     "select", request, watchdog.ASSETS)
    assert run["status"] == "PASS"
    decision = selected["decisions"]["FI1-840"]
    assert decision["stock"] is None and decision["stock_rule"] == "abstain"
    row = decision["scores"][0]
    assert isclose(row["old4"], archived_row["old4"], rel_tol=0, abs_tol=1e-12)
    assert isclose(row["S"], archived_row["S"], rel_tol=0, abs_tol=1e-12)
    assert isclose(min(row["means"]), archived_row["worst"], rel_tol=0, abs_tol=1e-12)
    assert decision["robust"] in {None, 0}
    watchdog.checkpoint("ARCHIVE_840_SEAL", status="SEALED", run=run, decision=decision,
                        inputs=dict(plant=pin(path), shuffle=pin(null), prefix=pin(crop),
                                    seal=pin(PREVIOUS / "SEAL_FI1.json"),
                                    stock_case=pin(PREVIOUS / "CASE_FI1.json"),
                                    prefix_witness=pin(PREVIOUS / "PREFIX_FI1.json")),
                        compact_witness=archived_seal["highest_ranked"], exact_messages=9,
                        prefix_replay_on_byte_matched_crops=9,
                        independent_terms_checked=selected["independent_terms_checked"])

    public = verify(data["public"], "generated/fg1605/public/W4-29-FI1-floor.json")
    answer = verify(data["opened_answer"], "generated/fg1605/sealed/W4-29-FI1-floor.answer.json")
    chosen = key if decision["robust"] == 0 else None
    grade_input = WORK / "eval/archive-840-grade-input.json"
    write(grade_input, dict(certificate=chosen, witness=key))
    graded = experiment.evaluate("archive-840", dict(known=840, cuts=CUTS, ending_status="TIME_CAP"),
                                  public, grade_input, answer)
    grade = graded["grade"] if chosen else graded["unselected_witness_grade"]
    assert grade == archive_case["unselected_witness_grade"] and grade["passed"]
    assert grade["correct"] == 1007 and grade["exact_messages"] == 9 and grade["crib_match"]
    assert len(grade["residuals"]) == 20
    assert all(r["body"] == 7 and r["status"] == "SAT" for r in grade["residuals"])
    watchdog.checkpoint("ARCHIVE_840", status="QUALIFIES" if chosen else "ABSTAINS",
                        stock_rule="abstain", robust_rule=decision["robust_rule"], grade=grade,
                        historical_caps=dict(prefix=900, ending=90),
                        historical_awake_seconds=dict(prefix=archive_case["phase_a"]["seconds"],
                                                      ending=archive_case["phase_b"]["seconds"]),
                        historical_cpu_seconds=dict(prefix=archive_case["phase_a"]["cpu_seconds"],
                                                    ending=archive_case["phase_b"]["cpu_seconds"]))
    return bool(chosen)


if __name__ == "__main__":
    experiment = Experiment()
    archive_qualifies = archive(experiment)
    comparisons = {stage: read(OUT / f"{stage}.json")["status"] for stage in ("PILOT", "CONFIRM")}
    assert any(status == "FAIL" for status in comparisons.values())
    watchdog.checkpoint("TIMED_PANEL", status="NOT_TRIGGERED", reason="PRACTICE_COMPARISON_FAILED",
                        practice=comparisons, archive_qualifies=archive_qualifies,
                        prefix_seconds=900, ending_seconds=90, roots_planned=4, plants_run=0,
                        shuffles_run=0, silent_caps=0, conclusive_shuffles=0,
                        plants_unrun=list(stock.ORDER), shuffles_unrun=list(stock.ORDER),
                        sealed_frontier=899, owner_gate_credit=0)
    experiment.close("PRACTICE_COMPARISON_FAILED")
