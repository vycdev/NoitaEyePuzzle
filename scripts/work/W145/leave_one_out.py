"""Audit whether omitting one of the four original windows localizes a bad crib."""

import argparse
from collections import Counter
from hashlib import sha256
from time import process_time

from audit import load_sealed
from followup_review import open_omitted
from query_review import check_trial
from reveal import verify_menu
from screen import JOIN_LIMITS, decision
from settings import GENERATED, RESULTS, chart_rows, corrected_chart, digest, read_json, write_json

CHECK_CPU = 130
AUDIT_CPU = 60


def check(public, previous, deadline):
    checked = {}
    counts = Counter()
    for label, recorded in previous["packets"].items():
        packet = public["packets"][label]
        verify_menu(packet, recorded)
        report = []
        cache = {}
        for omitted in range(len(packet["windows"])):
            windows = [window for i, window in enumerate(packet["windows"]) if i != omitted]
            alternatives = []
            for correction in recorded["menu"]:
                chart = corrected_chart(packet["chart"], correction)
                rows = chart_rows(windows, chart)
                if rows not in cache:
                    cache[rows] = decision(rows, len(chart), deadline, JOIN_LIMITS)
                alternatives.append(cache[rows])
            counts.update(t["status"] for t in alternatives)
            report.append(alternatives)
        checked[label] = {"menu": recorded["menu"], "trials": report}
    return {"packets": checked, "counts": dict(counts)}


def verify(public, omitted_choices, deadline):
    counts = Counter()
    for label, recorded in omitted_choices.items():
        packet = public["packets"][label]
        verify_menu(packet, recorded)
        verified = set()
        for omitted, trials in enumerate(recorded["trials"]):
            windows = [window for i, window in enumerate(packet["windows"]) if i != omitted]
            for correction, trial in zip(recorded["menu"], trials):
                chart = corrected_chart(packet["chart"], correction)
                key = chart_rows(windows, chart)
                if key in verified:
                    continue
                verified.add(key)
                check_trial(chart, windows, trial, deadline, counts)
    return dict(counts)


def localize(recorded, case):
    outcomes = [
        {"sat": [i for i, t in enumerate(trials) if t["status"] == "SAT"],
         "unknown": [i for i, t in enumerate(trials) if t["status"] == "UNKNOWN"]}
        for trials in recorded["trials"]
    ]
    expected = {"shared": None, "edited": 0, "mixed": 3}[case["arm"]]
    selected = [j for j, o in enumerate(outcomes) if o["sat"]]
    possible = [j for j, o in enumerate(outcomes) if o["sat"] or o["unknown"]]
    winner = selected[0] if len(selected) == 1 and selected == possible else None
    generating = recorded["menu"].index(case["fault"])
    unique_chart = [j for j, o in enumerate(outcomes) if o["sat"] == [generating] and not o["unknown"]]
    return {"language": case["language"], "case": case["case"], "arm": case["arm"],
            "winner": winner, "selected": selected, "possible": possible, "expected": expected,
            "unique_generating_after_omission": unique_chart,
            "feasible_chart_counts": [len(o["sat"]) for o in outcomes]}


def summarize(rows, audit):
    report = {}
    for arm in ("shared", "edited", "mixed"):
        group = [r for r in rows if r["arm"] == arm]
        report[arm] = {
            "unique_right": sum(r["winner"] is not None and r["winner"] == r["expected"] for r in group),
            "unique_wrong": sum(r["winner"] is not None and r["winner"] != r["expected"] for r in group),
            "all_omissions_feasible": sum(len(r["selected"]) == 4 for r in group),
            "generating_chart_identified_in_some_triple": sum(bool(r["unique_generating_after_omission"])
                                                             for r in group),
            "generating_chart_identified_in_all_triples": sum(len(r["unique_generating_after_omission"]) == 4
                                                            for r in group),
        }
    passed = (report["shared"]["all_omissions_feasible"] == 16
              and min(report["edited"]["unique_right"], report["mixed"]["unique_right"]) >= 12
              and not any(g["unique_wrong"] for g in report.values())
              and not audit.get("independent_unknown"))
    return {"by_arm": report, "localization_rule_met": passed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("main_seal")
    parser.add_argument("--review", help="SHA-256 of the sealed omission decisions")
    args = parser.parse_args()
    start = process_time()
    public, previous = load_sealed("main", args.main_seal)
    path = GENERATED / "omission_seal.json"
    if not args.review:
        evaluated = check(public, previous, start + CHECK_CPU)
        evaluated["main_seal_sha256"] = args.main_seal
        evaluated["public_sha256"] = digest(public)
        evaluated["cpu_seconds"] = process_time() - start
        write_json(path, evaluated)
        print(f"sealed omission {sha256(path.read_bytes()).hexdigest()} "
              f"after {evaluated['cpu_seconds']:.3f} CPU s: {evaluated['counts']}")
        return
    assert sha256(path.read_bytes()).hexdigest() == args.review
    sealed = read_json(path)
    assert sealed["public_sha256"] == digest(public) and sealed["main_seal_sha256"] == args.main_seal
    audit = verify(public, sealed["packets"], start + AUDIT_CPU - 5)
    omitted, _ = open_omitted(public, "main")
    cases = [localize(sealed["packets"][label], case) for label, case in omitted["cases"].items()]
    totals = summarize(cases, audit)
    final = {"main_seal_sha256": args.main_seal, "omission_seal_sha256": args.review,
             "checker_cpu_seconds": sealed["cpu_seconds"], "review_cpu_seconds": process_time() - start,
             "counts": sealed["counts"], "audit": audit, "totals": totals, "cases": cases}
    write_json(RESULTS / "omission_receipt.json", final)
    print(totals)
    print(audit)


if __name__ == "__main__":
    main()
