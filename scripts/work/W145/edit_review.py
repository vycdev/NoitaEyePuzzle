"""Independently audit edit pruning, then score the sealed one-edit repairs."""

import argparse
from collections import Counter
from time import process_time

from audit import load_sealed
from edit_proofs import verify_proof
from edit_screen import changed_rows, changed_windows, offered_names, solution_list
from followup_review import open_omitted, replay_plant
from reveal import compare, verify_menu
from settings import ORDER, RESULTS, chart_rows, corrected_chart, digest, write_json
from verify import AuditLimit, rank_groups, replay_physical, sealed_audit, verify_corner

AUDIT_CPU = 140


def edit_audit(public, seal, deadline):
    checked = Counter()
    projections = {"packets": {}}
    projected_input = {"packets": {}}
    for label, record in seal["packets"].items():
        packet = public["packets"][label]
        windows = packet["windows"]
        verify_menu(packet, record)
        p = len(packet["chart"])
        labels = offered_names(windows)
        for correction, chart_report in zip(record["menu"], record["charts"]):
            chart = corrected_chart(packet["chart"], correction)
            rows = chart_rows(windows, chart)
            live = set(range(len(rows)))
            for proof in chart_report["proofs"]:
                live.intersection_update(verify_proof(rows, p, proof))
                checked["pruning_proofs"] += 1
            assert chart_report["pruned"] == (len(rows) - len(live)) * (len(labels) - 1)
            checked["pruned_hypotheses"] += chart_report["pruned"]
            expected = [(i, b) for i in sorted(live) for b in labels if rows[i][1] != b]
            observed = [(i, b) for i, b, _ in chart_report["trials"]]
            assert observed == expected

            unchanged = chart_report["unchanged"]
            if chart_report["proofs"]:
                assert unchanged == {"status": "UNSAT", "reason": "certificate"}
                checked["unchanged_certificate"] += 1
                variants = []
            else:
                variants = [(None, unchanged)]
            variants.extend(([i, b], t) for i, b, t in chart_report["trials"])
            for edit, trial in variants:
                candidate_rows = rows if edit is None else changed_rows(rows, *edit)
                if trial["status"] == "SAT":
                    candidate_windows = changed_windows(windows, edit)
                    replay_physical(chart, candidate_windows, trial["witness"])
                    checked["legal_witnesses"] += 1
                elif trial["status"] == "UNKNOWN":
                    checked["primary_unknown"] += 1
                elif process_time() >= deadline:
                    checked["independent_unknown"] += 1
                else:
                    groups, reason = rank_groups(candidate_rows, p)
                    if reason is None:
                        assert trial["reason"] == "complete_search"
                        try:
                            verify_corner(candidate_rows, groups, p, trial, min(deadline, process_time() + .2))
                        except AuditLimit:
                            checked["independent_unknown"] += 1
                        else:
                            checked["confirmed_exhaustion"] += 1
                    else:
                        assert trial["reason"] == reason
                        checked["structural_rejections"] += 1
        found = [(i, tag, trial) for i, tag, trial in solution_list(record) if trial["status"] == "SAT"]
        unknown = sum(trial["status"] == "UNKNOWN" for _, _, trial in solution_list(record))
        if record["winner"] is None:
            assert len(found) != 1 or unknown
            continue
        assert len(found) == 1 and not unknown
        i, tag, trial = found[0]
        assert record["winner"] == [i, tag]
        projections["packets"][label] = {
            "menu": [record["menu"][i]], "joined": [{**trial, "projection": record["projection"]}],
        }
        projected_input["packets"][label] = {
            "chart": packet["chart"], "windows": changed_windows(windows, tag)
        }
    if projections["packets"]:
        checked.update(sealed_audit(projected_input, projections, deadline))
    return dict(checked)


def evaluate_packet(packet, report, answer, runes):
    dose = answer["dose"]
    truth = [w["glyphs"][dose + 1:dose + 9] for w in answer["windows"]]
    detected = []
    repaired = []
    for index, (window, source) in enumerate(zip(packet["windows"], answer["windows"])):
        corrected = {"glyphs": window["glyphs"], "names": source["names"]}
        repaired.append(corrected)
        for site, (given, exact) in enumerate(zip(window["names"], source["names"])):
            if given != exact:
                detected.append([index, site, given])
    moves = replay_plant({"chart": packet["chart"], "windows": repaired}, answer, runes)
    assert sorted(detected) == sorted(answer["changes"])
    chart = report["menu"].index(answer["fault"])
    n = len(detected)
    actual_edit = None
    if n == 1:
        w, site, _ = detected[0]
        actual_edit = [w * dose + site, answer["windows"][w]["names"][site]]
    expected = [chart, actual_edit] if n <= 1 else None
    actual_status = "UNSAT"
    counts = Counter()
    alternatives = Counter()
    for i, tag, trial in solution_list(report):
        status = trial["status"]
        counts[status] += 1
        if [i, tag] == expected:
            actual_status = status
        if status == "SAT" and [i, tag] != expected:
            alternatives["same_chart" if i == chart else "different_chart"] += 1
            alternatives["no_edit" if tag is None else "edited"] += 1
    right = report["winner"] is not None and report["winner"] == expected
    return {
        "language": answer["language"], "case": answer["case"], "changes": n, "fault": answer["fault"],
        "expected_hypothesis": expected, "found_hypothesis": report["winner"],
        "right_unique": right, "actual_status": actual_status, "status_counts": dict(counts),
        "alternative_completions": dict(alternatives), "pruned": sum(c["pruned"] for c in report["charts"]),
        "predictions": compare(report["predictions"], truth), "paired_plant_moves": moves,
    }


def summarize(cases, audit):
    report = {}
    for dose in range(3):
        group = [r for r in cases if r["changes"] == dose]
        predictions = Counter()
        for row in group:
            predictions.update(row["predictions"])
        qualified = [r for r in group if r["right_unique"]]
        report[dose] = {
            "cases": len(group), "uniquely_correct": len(qualified),
            "correct_feasible": sum(r["actual_status"] == "SAT" for r in group),
            "potential_correct_unique": sum(r["actual_status"] != "UNSAT"
                                            and not r["alternative_completions"]
                                            for r in group),
            "any_feasible": sum(r["status_counts"].get("SAT", 0) > 0 for r in group),
            "any_potential": sum(r["status_counts"].get("SAT", 0) + r["status_counts"].get("UNKNOWN", 0) > 0
                                 for r in group),
            "unknown_hypotheses": sum(r["status_counts"].get("UNKNOWN", 0) for r in group),
            "predictions": dict(predictions),
            "wrong_on_unique_correct": sum(r["predictions"]["wrong"] for r in qualified),
        }
    positive, control = report[1], report[2]
    if (positive["uniquely_correct"] >= 12 and control["any_potential"] <= 2
            and not positive["wrong_on_unique_correct"] and report[0]["correct_feasible"] == 16
            and not (audit.get("independent_unknown") or audit.get("unanimity_audit_unknown"))):
        outcome = "MET"
    elif (positive["potential_correct_unique"] < 12 or control["any_feasible"] > 2
          or positive["wrong_on_unique_correct"]):
        outcome = "FAILED"
    else:
        outcome = "UNKNOWN"
    return {"by_edit_count": report, "qualification": outcome}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seal_sha256")
    args = parser.parse_args()
    start = process_time()
    public, seal = load_sealed("edit", args.seal_sha256)
    audit = edit_audit(public, seal, start + AUDIT_CPU - 5)
    audit_cpu = process_time() - start
    omitted, runes = open_omitted(public, "edit")
    cases = [
        evaluate_packet(public["packets"][label], seal["packets"][label], answer, runes[answer["language"]])
        for label, answer in omitted["cases"].items()
    ]
    totals = summarize(cases, audit)
    output = {"seal_sha256": args.seal_sha256, "public_sha256": digest(public),
              "omitted_sha256": public["commitment"], "checker_cpu_seconds": seal["cpu_seconds"],
              "audit": audit, "audit_cpu_seconds": audit_cpu, "review_total_cpu_seconds": process_time() - start,
              "counts": seal["counts"], "totals": totals, "cases": cases}
    write_json(RESULTS / "edit_receipt.json", output)
    print(totals)
    print(f"audit {audit} in {audit_cpu:.3f} CPU s")


if __name__ == "__main__":
    main()
