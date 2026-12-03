"""Extend the window ending at the most disputed chart coordinate."""

import argparse
from collections import Counter
from hashlib import sha256
from time import process_time

from audit import load_sealed
from followup_review import open_omitted
from query_review import check_trial
from screen import JOIN_LIMITS, decision
from settings import GENERATED, RESULTS, chart_rows, corrected_chart, digest, write_json

CPU_LIMIT = 60


def choose(public, seal):
    plan = {}
    for label, recorded in seal["packets"].items():
        packet = public["packets"][label]
        assert all(t["status"] != "UNKNOWN" for t in recorded["joined"])
        viable = [change for change, trial in zip(recorded["menu"], recorded["joined"])
                  if trial["status"] == "SAT"]
        assert len(viable) >= 2
        charts = [corrected_chart(packet["chart"], change) for change in viable]
        score = [
            len({chart[window["glyphs"][-1]] for chart in charts})
            for window in packet["windows"]
        ]
        index = max(range(len(score)), key=lambda i: (score[i], -i))
        plan[label] = {"selected": index, "score": score, "viable_corrections": viable}
    return plan


def one_world(packet, plan, paths, truth, dose, deadline, audit):
    counts = []
    for span in (1, 2):
        retained = []
        for i, world in enumerate(paths):
            windows = list(packet["windows"])
            windows[i] = {"glyphs": world[:dose + 1 + span], "names": packet["windows"][i]["names"]}
            assert world[:dose + 1] == packet["windows"][i]["glyphs"]
            trials = []
            for correction in plan["viable_corrections"]:
                chart = corrected_chart(packet["chart"], correction)
                result = decision(chart_rows(windows, chart), len(chart), deadline, JOIN_LIMITS)
                check_trial(chart, windows, result, deadline, audit)
                trials.append(result["status"])
            proved = [c for c, status in zip(plan["viable_corrections"], trials) if status == "SAT"]
            potential = [c for c, status in zip(plan["viable_corrections"], trials) if status != "UNSAT"]
            assert truth in potential
            retained.append({
                "unique": proved == potential == [truth],
                "possibly_unique": all(c == truth for c in proved),
                "confirmed": len(proved), "potential": len(potential),
            })
        counts.append(retained)
    return counts


def report(rows, condition):
    group = [r for r in rows if condition(r)]
    totals = {}
    for i, span in enumerate((1, 2)):
        selected = sum(r["windows"][i][r["selected"]]["unique"] for r in group)
        selected_possible = sum(r["windows"][i][r["selected"]]["possibly_unique"] for r in group)
        baseline = sum(sum(t["unique"] for t in r["windows"][i]) for r in group)
        baseline_possible = sum(sum(t["possibly_unique"] for t in r["windows"][i]) for r in group)
        totals[span] = {"selected": selected, "selected_possible": selected_possible,
                        "uniform_expected": baseline / 4, "uniform_possible_expected": baseline_possible / 4,
                        "worlds": len(group)}
    return totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("leaf_seal")
    args = parser.parse_args()
    start = process_time()
    public, seal = load_sealed("leaf", args.leaf_seal)
    positions = choose(public, seal)
    choice_path = GENERATED / "leaf_extension_plan.json"
    write_json(choice_path, {"input_sha256": digest(public), "choices": positions})
    choice_hash = sha256(choice_path.read_bytes()).hexdigest()
    print(f"sealed additional-incident selections {choice_hash}", flush=True)

    omitted, _ = open_omitted(public, "leaf")
    rows = []
    audit = Counter()
    for label, case in omitted["cases"].items():
        packet = public["packets"][label]
        plan = positions[label]
        for role, paths, correction in (
                ("reported", [w["glyphs"] for w in case["windows"]], []),
                ("alternate", case["alternative_paths"], case["fault_pair"])):
            results = one_world(packet, plan, paths, correction, case["dose"], start + CPU_LIMIT, audit)
            rows.append({"language": case["language"], "case": case["case"], "dose": case["dose"],
                         "world": role, "windows": results, "selected": plan["selected"]})
    totals = report(rows, lambda r: True)
    at36 = report(rows, lambda r: r["dose"] == 36)
    face = totals[1]
    if (face["selected"] >= 18 and face["selected"] - face["uniform_possible_expected"] >= 5
            and not audit.get("independent_unknown")):
        decision_status = "MET"
    elif face["selected_possible"] < 18 or face["selected_possible"] - face["uniform_expected"] < 5:
        decision_status = "FAILED"
    else:
        decision_status = "UNKNOWN"
    output = {"selection_seal_sha256": choice_hash, "leaf_seal_sha256": args.leaf_seal,
              "totals": totals, "at_36": at36, "outcome": decision_status,
              "cases": rows, "audit": dict(audit), "cpu_seconds": process_time() - start}
    write_json(RESULTS / "leaf_extension_receipt.json", output)
    print(totals)
    print(f"At 36 moves {at36}, {decision_status} after {output['cpu_seconds']:.3f} CPU s")


if __name__ == "__main__":
    main()
