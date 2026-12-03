"""Verify two physical worlds for each visible key-change disclosure."""

import argparse
from collections import Counter
from time import process_time

from audit import load_sealed
from edit_review import edit_audit
from edit_screen import solution_list
from followup_review import open_omitted, replay_plant
from reveal import compare, planted_key
from settings import ORDER, RESULTS, digest, write_json
from verify import physical_tables

AUDIT_CPU = 140


def check_worlds(answer):
    base = planted_key(answer["base_parameters"])
    alternate = tuple(answer["other_key"])
    chart = answer["chart"]
    ranks = dict(answer["ranks"])
    base_forward, base_reverse = physical_tables(chart, ranks, base)
    new_forward, new_reverse = physical_tables(chart, ranks, alternate)
    dose = answer["dose"]
    donor = answer["donor"]
    window = answer["windows"][3]
    actual = window["names"]
    modified = actual[:dose - 1] + [donor] + actual[dose:]
    ordinary = answer["ordinary_glyphs"]
    mixed = answer["mixed_glyphs"]
    edited = answer["edited_glyphs"]
    assert ordinary[:dose] == mixed[:dose] == edited[:dose]
    assert mixed[dose] == edited[dose] != ordinary[dose]
    assert mixed[dose + 1:] != edited[dose + 1:]
    for forward, reverse, names, glyphs in (
            (base_forward, base_reverse, actual, ordinary),
            (base_forward, base_reverse, modified, edited),
            (new_forward, new_reverse, actual, mixed)):
        assert all(forward[b][s] == t and reverse[b][t] == s and s != t
                   for s, b, t in zip(glyphs, names, glyphs[1:]))
    protected = {(ranks[b] - chart[s]) % ORDER for s, b in zip(ordinary[:dose - 1], actual)}
    changed = {d for d in range(ORDER) if base[d] != alternate[d]}
    assert not changed & protected and len(changed) == answer["trade_size"] <= 7
    target = (ranks[actual[dose - 1]] - chart[ordinary[dose - 1]]) % ORDER
    donor_d = (ranks[donor] - chart[ordinary[dose - 1]]) % ORDER
    assert target == answer["old_difference"] and donor_d == answer["donor_difference"]
    assert target in changed and alternate[target] == base[donor_d]
    assert any((ranks[b] - chart[s]) % ORDER == target for sibling in answer["windows"][:3]
               for s, b in zip(sibling["glyphs"][:dose], sibling["names"][:dose]))
    return modified


def evaluate(packet, record, answer, runes):
    dose = answer["dose"]
    physical = replay_plant(packet, answer, runes)
    modification = check_worlds(answer)
    chart = record["menu"].index(answer["fault"])
    mixed = answer["arm"] == "visible_mixed"
    edited_hypothesis = [chart, [3 * dose + dose - 1, answer["donor"]]] if mixed else [chart, None]
    choices = [(i, edit, trial) for i, edit, trial in solution_list(record) if trial["status"] == "SAT"]
    assert any([i, edit] == edited_hypothesis for i, edit, _ in choices)
    actual_truth = [w["glyphs"][dose + 1:] for w in answer["windows"]]
    result = {
        "language": answer["language"], "case": answer["case"], "arm": answer["arm"],
        "chart_fault": answer["fault"], "trade_size": answer["trade_size"],
        "joint_choices": len(choices),
        "unknown_choices": sum(trial["status"] == "UNKNOWN" for _, _, trial in solution_list(record)),
        "any_no_edit": any(edit is None for _, edit, _ in choices),
        "generating_chart_no_edit": any(edit is None and i == chart for i, edit, _ in choices),
        "single_expected_explanation": record["winner"] == edited_hypothesis,
        "forecast_actual": compare(record["predictions"], actual_truth),
        "physical_moves": physical,
    }
    if mixed:
        edited_truth = actual_truth[:3] + [answer["edited_glyphs"][dose + 1:]]
        result["forecast_other_world"] = compare(record["predictions"], edited_truth)
        result["world_suffix_disagreement"] = sum(a != b for a, b in zip(edited_truth[-1], actual_truth[-1]))
        assert not result["forecast_other_world"]["wrong"]
        assert modification[dose - 1] != packet["windows"][3]["names"][dose - 1]
    return result


def summarize(rows, missing):
    summary = {}
    for arm in ("visible_mixed", "ordinary_shared"):
        group = [r for r in rows if r["arm"] == arm]
        predictions = Counter()
        for row in group:
            predictions.update(row["forecast_actual"])
        summary[arm] = {
            "cases": len(group),
            "unique_expected_explanation": sum(r["single_expected_explanation"] for r in group),
            "any_no_edit": sum(r["any_no_edit"] for r in group),
            "generating_chart_no_edit": sum(r["generating_chart_no_edit"] for r in group),
            "unknown_choices": sum(r["unknown_choices"] for r in group),
            "forecasts": dict(predictions),
            "wrong_prediction_cases": sum(bool(r["forecast_actual"]["wrong"]) for r in group),
        }
    mixed = [r for r in rows if r["arm"] == "visible_mixed"]
    adverse = sum(r["single_expected_explanation"] and bool(r["forecast_actual"]["wrong"]) for r in mixed)
    summary.update(
        explicit_pairs=len(mixed), missing=len(missing), constructive_threshold_met=len(mixed) >= 12,
        unique_shared_explanations_with_mixed_errors=adverse, forecasting_threshold_met=adverse >= 3,
    )
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seal_sha256")
    args = parser.parse_args()
    start = process_time()
    public, seal = load_sealed("alias", args.seal_sha256)
    audit = edit_audit(public, seal, start + AUDIT_CPU - 5)
    audit_cpu = process_time() - start
    omitted, runes = open_omitted(public, "alias")
    cases = []
    example = None
    for label, answer in sorted(omitted["cases"].items(), key=lambda item: (
            item[1]["language"], item[1]["case"], item[1]["arm"])):
        packet = public["packets"][label]
        record = seal["packets"][label]
        row = evaluate(packet, record, answer, runes[answer["language"]])
        cases.append(row)
        if (example is None and row["arm"] == "visible_mixed" and row["single_expected_explanation"]
                and row["forecast_actual"]["wrong"]):
            example = {"packet": packet, "answer": answer, "forecast": record["predictions"],
                       "chart_and_edit": record["winner"], "evaluation": row}
    totals = summarize(cases, omitted["missing"])
    output = {"seal_sha256": args.seal_sha256, "public_sha256": digest(public),
              "omitted_sha256": public["commitment"], "checker_cpu_seconds": seal["cpu_seconds"],
              "audit": audit, "audit_cpu_seconds": audit_cpu, "review_total_cpu_seconds": process_time() - start,
              "counts": seal["counts"], "example": example, "totals": totals, "cases": cases}
    write_json(RESULTS / "alias_receipt.json", output)
    print(totals)
    print(f"audit {audit} in {audit_cpu:.3f} CPU s")


if __name__ == "__main__":
    main()
