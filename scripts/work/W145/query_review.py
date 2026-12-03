"""Audit and evaluate the preselected one-transition chart queries."""

import argparse
from collections import Counter
from time import process_time

from audit import load_sealed
from followup_review import open_omitted, replay_plant
from reveal import verify_menu
from settings import ORDER, RESULTS, chart_rows, corrected_chart, digest, write_json
from verify import AuditLimit, rank_groups, replay_physical, verify_corner

AUDIT_CPU = 150


def check_trial(chart, windows, trial, deadline, counts):
    if trial["status"] == "SAT":
        replay_physical(chart, windows, trial["witness"])
        counts["feasibility_witnesses"] += 1
        return
    if trial["status"] == "UNKNOWN" or process_time() >= deadline:
        counts["unknown"] += 1
        return
    rows = chart_rows(windows, chart)
    groups, cause = rank_groups(rows, ORDER)
    if cause is None:
        assert trial["reason"] == "complete_search"
        try:
            verify_corner(rows, groups, ORDER, trial, min(deadline, process_time() + .2))
        except AuditLimit:
            counts["independent_unknown"] += 1
        else:
            counts["confirmed_exhaustion"] += 1
    else:
        assert trial["reason"] == cause
        counts["local_rejections"] += 1


def verify_queries(public, seal, deadline):
    counts = Counter()
    for label, recorded in seal["packets"].items():
        packet = public["packets"][label]
        windows = packet["windows"]
        verify_menu(packet, recorded)
        for correction, trial in zip(recorded["menu"], recorded["training"]):
            chart = corrected_chart(packet["chart"], correction)
            check_trial(chart, windows, trial, deadline, counts)
        viable = [i for i, t in enumerate(recorded["training"]) if t["status"] == "SAT"]
        if not recorded["eligible"]:
            assert not (2 <= len(viable) <= 8) or any(t["status"] == "UNKNOWN" for t in recorded["training"])
            continue
        assert viable == recorded["chart_indices"] and len(recorded["queries"]) == len(windows)
        scores = []
        for w, proposals in enumerate(recorded["queries"]):
            possible = [0] * ORDER
            assert len(proposals) == len(viable)
            for i, options in zip(viable, proposals):
                chart = corrected_chart(packet["chart"], recorded["menu"][i])
                assert len(options) == ORDER
                for glyph, trial in enumerate(options):
                    observations = list(windows)
                    observations[w] = {"glyphs": windows[w]["glyphs"] + [glyph], "names": windows[w]["names"]}
                    check_trial(chart, observations, trial, deadline, counts)
                    possible[glyph] += trial["status"] != "UNSAT"
            scores.append([max(possible), -sum(n == 1 for n in possible),
                           sum(sum(range(n)) for n in possible)])
        assert scores == recorded["scores"]
        assert recorded["selected"] == sorted((score, i) for i, score in enumerate(scores))[0][1]
    return dict(counts)


def score_case(packet, recorded, answer, runes):
    moves = replay_plant(packet, answer, runes)
    i = recorded["menu"].index(answer["fault"])
    assert recorded["training"][i]["status"] != "UNSAT"
    base_counts = Counter(t["status"] for t in recorded["training"])
    out = {"language": answer["language"], "case": answer["case"], "eligible": recorded["eligible"],
           "fault": answer["fault"], "verified_plant_moves": moves, "training_counts": dict(base_counts)}
    if not recorded["eligible"]:
        return out
    answer_column = recorded["chart_indices"].index(i)
    choices = []
    for j, candidate in enumerate(recorded["queries"]):
        next_glyph = answer["windows"][j]["glyphs"][answer["dose"] + 1]
        scores = [trial[next_glyph]["status"] for trial in candidate]
        assert scores[answer_column] != "UNSAT"
        found = [index for index, status in enumerate(scores) if status == "SAT"]
        possible = [index for index, status in enumerate(scores) if status != "UNSAT"]
        choices.append({"next_glyph": next_glyph, "confirmed_charts": len(found),
                        "possible_charts": len(possible), "right_unique": found == possible == [answer_column],
                        "right_potentially_unique": not any(index != answer_column for index in found)})
    return {**out, "choices": choices, "selected": recorded["selected"], "scores": recorded["scores"]}


def summarize(cases, audit):
    eligible = [r for r in cases if r["eligible"]]
    selected = 0
    selected_possible = 0
    uniform_fourfold = 0
    uniform_possible_fourfold = 0
    first = 0
    guarantee = 0
    for row in eligible:
        choices = row["choices"]
        pick = choices[row["selected"]]
        selected += pick["right_unique"]
        selected_possible += pick["right_potentially_unique"]
        uniform_fourfold += sum(c["right_unique"] for c in choices)
        uniform_possible_fourfold += sum(c["right_potentially_unique"] for c in choices)
        first += choices[0]["right_unique"]
        guarantee += row["scores"][row["selected"]][0] == 1
    n = len(eligible)
    if (n >= 4 and selected * 4 >= 3 * n and selected * 4 - uniform_possible_fourfold >= 8
            and not audit.get("independent_unknown")):
        outcome = "MET"
    elif n < 4 or selected_possible * 4 < 3 * n or selected_possible * 4 - uniform_fourfold < 8:
        outcome = "FAILED"
    else:
        outcome = "UNKNOWN"
    return {"eligible": n, "selected_unique": selected, "selected_possible_unique": selected_possible,
            "uniform_expected_unique": uniform_fourfold / 4,
            "uniform_possible_expected_unique": uniform_possible_fourfold / 4,
            "first_window_unique": first, "worst_case_unique": guarantee, "qualification": outcome}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seal_sha256")
    args = parser.parse_args()
    start = process_time()
    public, seal = load_sealed("query", args.seal_sha256)
    audit = verify_queries(public, seal, start + AUDIT_CPU - 5)
    audit_cpu = process_time() - start
    omitted, runes = open_omitted(public, "query")
    cases = [score_case(public["packets"][label], seal["packets"][label], answer, runes[answer["language"]])
             for label, answer in omitted["cases"].items()]
    totals = summarize(cases, audit)
    summary = {"seal_sha256": args.seal_sha256, "public_sha256": digest(public),
               "omitted_sha256": public["commitment"], "checker_cpu_seconds": seal["cpu_seconds"],
               "audit": audit, "audit_cpu_seconds": audit_cpu, "review_total_cpu_seconds": process_time() - start,
               "counts": seal["counts"], "totals": totals, "cases": cases}
    write_json(RESULTS / "query_receipt.json", summary)
    print(totals)
    print(f"audit {audit} in {audit_cpu:.3f} CPU s")


if __name__ == "__main__":
    main()
