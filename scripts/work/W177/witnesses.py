"""Complete and replay legal charts for predeclared synthetic overhangs."""

import argparse
import json
from itertools import combinations

import boundary_screen as sc
from audit import CHALLENGES, GRADE, literal_source, mask_contains, mismatch_counts
from joint import complete_chart, literal_verify, solve_chart
from source_bank import anneal, coordinate_problem, starting_digits

COMPLETIONS = sc.WORK / "completions.jsonl"
CERTIFICATES = sc.RESULTS / "overhangs.json"


def complete(case, chart_seed, anneal_seed):
    rows = tuple(map(tuple, case["rows"]))
    periods = tuple(case["periods"])
    windows = case["windows"]
    used, output_terms, source_terms = coordinate_problem(rows, periods, windows, 0, (1, 2))
    state, triples, moves = solve_chart(output_terms, 5, chart_seed)
    result = {"id": case["id"], "chart_status": state, "chart_moves": moves}
    if state != "chart":
        return {**result, "status": state, "chart_certificate": triples}
    chart = complete_chart(used, triples)
    start_support = literal_verify(rows, periods, chart, windows, 0, (1, 2))
    initial = starting_digits(used, output_terms, chart)
    best, support, proposals, audits = anneal(output_terms, source_terms, initial, anneal_seed)
    chart = complete_chart(used, [tuple(best[pos] for pos in term) for term in output_terms])
    assert literal_verify(rows, periods, chart, windows, 0, (1, 2)) == support
    return {**result, "status": "witness" if support <= 27 else "UNKNOWN", "chart": chart,
            "support": support, "start_support": start_support, "proposals": proposals, "audits": audits}


def rows_from_jsonl(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines()]


def solve():
    cases = sc.read(CHALLENGES)
    existing = rows_from_jsonl(COMPLETIONS)
    pin = sc.digest(CHALLENGES)
    assert all(r["challenges"] == pin and r["id"] == c["id"] for r, c in zip(existing, cases))
    assert len(existing) <= len(cases)
    done = 0
    for case in cases[len(existing):]:
        packet_id = case["id"]
        result = complete(case, 202612031780000 + packet_id, 202612031781000 + packet_id)
        sc.append(COMPLETIONS, {"challenges": pin, **result})
        done += 1
    return {"new_completions": done, "total_cases": len(cases)}


def changed_equalities(original, alternate):
    left, right = ([cell for row in source for cell in row] for source in (original, alternate))
    return sum((left[i] == left[j]) != (right[i] == right[j])
               for i, j in combinations(range(len(left)), 2))


def replay():
    raw = rows_from_jsonl(COMPLETIONS)
    cases = sc.read(CHALLENGES)
    grading = sc.read(GRADE)
    pin = sc.digest(CHALLENGES)
    assert grading["challenges"] == pin and len(cases) == len(grading["grading"])
    truth_by_id = {packet["id"]: packet for packet in sc.read(sc.TRUTH)["packets"]}
    receipt = []
    for case, meta in zip(cases, grading["grading"]):
        packet_id = case["id"]
        assert packet_id == meta["id"]
        truth = truth_by_id[packet_id]
        rows, periods, wrong = case["rows"], case["periods"], case["windows"]
        plant = literal_source(rows, periods, truth["chart"], tuple(map(tuple, truth["bank"])))
        assert mismatch_counts(plant, wrong) == meta["plant_mismatch_counts"]
        assert any(meta["plant_mismatch_counts"])
        true = meta["true_windows"]
        assert not any(mismatch_counts(plant, true))
        assert all(mask_contains(window, "hinted") for window in true)
        assert not mask_contains(wrong[meta["leg"]], "hinted")
        if len(receipt) >= len(raw):
            receipt.append({"case": case, **meta, "status": "unrun"})
            continue
        completed = raw[len(receipt)]
        assert completed["challenges"] == pin and completed["id"] == packet_id
        result = {"case": case, **meta, **completed}
        if completed["status"] == "witness":
            witness = literal_source(rows, periods, completed["chart"])
            support = set().union(*map(set, witness))
            assert len(support) == completed["support"]
            bank = sorted(support)
            bank.extend([cell for cell in sc.CUBE if cell not in support][:27 - len(bank)])
            assert len(bank) == len(set(bank)) == 27 and support <= set(bank)
            assert not any(mismatch_counts(witness, wrong))
            result["bank"] = bank
            result["changed_source_equalities"] = changed_equalities(plant, witness)
            assert result["changed_source_equalities"] > 0
        receipt.append(result)
    verified = [r for r in receipt if r["status"] == "witness"]
    evaluation = sc.read(sc.RESULTS / "evaluation.json")
    boards = evaluation["boards"]["hinted"]
    assert evaluation["pins"]["protocol"] == sc.protocol_pin()
    criteria = {
        "placement": boards["two"]["correct_dual_unique_true"] >= 40,
        "null": boards["one"]["false_dual"] <= 4 and boards["one"]["packets"] == 48,
        "rejections": len(verified) >= 12,
    }
    summary = {"challenges": len(cases), "verified": len(verified),
               "verified_and_alias_eligible": sum(r["alias_eligible"] for r in verified),
               "unknown": sum(r["status"] in ("UNKNOWN", "unrun") for r in receipt),
               "capacity_certificates": sum(r["status"] == "capacity" for r in receipt),
               "proposals": sum(r.get("proposals", 0) for r in receipt),
               "starting_chart_moves": sum(r.get("chart_moves", 0) for r in receipt),
               "objective_audits": sum(r.get("audits", 0) for r in receipt),
               "criteria": criteria, "primary_pass": all(criteria.values())}
    sc.write(CERTIFICATES, {"pins": {"protocol": sc.protocol_pin(), "challenges": pin,
                                    "graded_challenges": sc.digest(GRADE),
                                    "search": sc.digest(COMPLETIONS) if COMPLETIONS.exists() else None},
                           **summary, "certificates": receipt})
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("solve", "replay"))
    args = parser.parse_args()
    sc.run_stage(f"overhang_{args.stage}", {"solve": solve, "replay": replay}[args.stage])
