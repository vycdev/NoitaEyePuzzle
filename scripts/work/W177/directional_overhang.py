"""Audit whether a legal overhang can preserve a supplied exact receiver endpoint."""

import argparse
from collections import Counter

import boundary_screen as sc
import precision
from audit import literal_source, mask_contains, mismatch_counts
from scripts.work.W154.replay import coordinate_graph, graph_summary
from witnesses import changed_equalities, complete, rows_from_jsonl

CHALLENGES = sc.WORK / "directional_challenges.json"
GRADE = sc.WORK / "directional_grade.json"
SOLVED = sc.WORK / "directional_solved.jsonl"
REPORT = sc.RESULTS / "directional_overhang.json"
ANNOTATIONS = ("start", "end")


def ordered_extensions(tracts, annotation, menu):
    for extension in range(1, 4):
        for leg, (a, b, width) in enumerate(tracts):
            if annotation == "start":
                enlarged = (a, b, width + extension)
            else:
                enlarged = (a - extension, b - extension, width + extension)
            if enlarged in menu:
                tested = list(tracts)
                tested[leg] = enlarged
                yield leg, tested


def prepare():
    rows_by_id = {packet["id"]: packet["rows"] for packet in sc.read(precision.PUBLIC)}
    records, problems, grades = [], [], []
    menu = set(sc.plant_menu())
    for truth in sc.read(precision.PRIVATE)["packets"]:
        if truth["arm"] != "two":
            continue
        packet_id, tracts, chart = truth["id"], truth["tracts"], truth["chart"]
        rows = rows_by_id[packet_id]
        periods = sc.PERIODS[truth["tuple_index"]]
        source = literal_source(rows, periods, chart)
        assert not any(mismatch_counts(source, tracts))
        for idx, annotation in enumerate(ANNOTATIONS):
            totals = Counter()
            saved = False
            for leg, proposed in ordered_extensions(tracts, annotation, menu):
                totals["geometry"] += 1
                mismatches = mismatch_counts(source, proposed)
                assert not mismatches[1 - leg]
                edges, _ = coordinate_graph(rows, periods, proposed, chart)
                graph_summary_result = graph_summary(edges)
                old_result = sc.prior.prior.stages(rows, periods, proposed, 0)["combined"]
                assert graph_summary_result["rejected"] == old_result["rejected"]
                assert graph_summary_result["classes"] == old_result["classes"]
                assert graph_summary_result["colliding_labels"] == [list(pair) for pair in old_result["colliding_labels"]]
                if graph_summary_result["rejected"]:
                    totals["collision"] += 1
                elif mismatches[leg]:
                    totals["wrong_closure_survivor"] += 1
                    if not saved:
                        problems.append({"id": packet_id, "annotation": idx, "rows": rows,
                                         "periods": periods, "windows": proposed})
                        grades.append({"id": packet_id, "annotation": idx, "tracts": tracts,
                                       "stratum": truth["stratum"], "chart": chart, "mismatches": mismatches})
                        saved = True
                else:
                    totals["literal_extension"] += 1
            records.append({"id": packet_id, "annotation": idx, "stratum": truth["stratum"], "counts": totals})
    sc.write(CHALLENGES, problems)
    sc.write(GRADE, {"pin": sc.digest(CHALLENGES), "survey": records, "grade": grades})
    return {"surveyed_plants": len(records) // 2, "independently_replayed_declarations": sum(
        item["counts"]["geometry"] for item in records), "challenges": len(problems)}


def solve():
    problems = sc.read(CHALLENGES)
    existing = rows_from_jsonl(SOLVED)
    pin = sc.digest(CHALLENGES)
    assert len(existing) <= len(problems)
    assert all(r["pin"] == pin and r["id"] == c["id"] and r["annotation"] == c["annotation"]
               for r, c in zip(existing, problems))
    for case in problems[len(existing):]:
        offset = 1000 * case["annotation"] + case["id"]
        solved = complete(case, 202612031850000 + offset, 202612031852000 + offset)
        sc.append(SOLVED, {"pin": pin, "annotation": case["annotation"], **solved})
    return {"completed": len(problems)}


def verify():
    public, grades = sc.read(CHALLENGES), sc.read(GRADE)
    pin = sc.digest(CHALLENGES)
    assert pin == grades["pin"] and len(public) == len(grades["grade"])
    solved = rows_from_jsonl(SOLVED)
    surveys = {stratum: {arm: Counter() for arm in ANNOTATIONS} for stratum in precision.STRATA}
    for item in grades["survey"]:
        tally = surveys[item["stratum"]][ANNOTATIONS[item["annotation"]]]
        tally["plants"] += 1
        tally.update(item["counts"])
        tally["plants_with_challenge"] += item["counts"].get("wrong_closure_survivor", 0) > 0
    records = []
    for i, (case, expected) in enumerate(zip(public, grades["grade"])):
        idx = case["annotation"]
        assert case["id"] == expected["id"] and idx == expected["annotation"]
        tracts = expected["tracts"]
        rows, periods, windows = case["rows"], case["periods"], case["windows"]
        assert sum(tuple(w) != tuple(t) for w, t in zip(windows, tracts)) == 1
        for (a, b, width), (orig_a, orig_b, orig_width) in zip(windows, tracts):
            assert b - a == orig_b - orig_a and mask_contains((a, b, width), "hinted") and width <= 18
            assert orig_width <= width <= orig_width + 3
            if idx == 0:
                assert a == orig_a and b == orig_b
            else:
                assert a + width == orig_a + orig_width and b + width == orig_b + orig_width
        plant = literal_source(rows, periods, expected["chart"])
        assert mismatch_counts(plant, windows) == expected["mismatches"] and any(expected["mismatches"])
        tally = surveys[expected["stratum"]][ANNOTATIONS[idx]]
        found = solved[i] if i < len(solved) else {"status": "unrun"}
        if i < len(solved):
            assert found["pin"] == pin and found["id"] == case["id"] and found["annotation"] == idx
        tally[found["status"]] += 1
        record = {"case": case, "tracts": tracts, "stratum": expected["stratum"], **found}
        if found["status"] == "witness":
            alternate = literal_source(rows, periods, found["chart"])
            assert not any(mismatch_counts(alternate, windows))
            assert len(set().union(*map(set, alternate))) == found["support"]
            record["changed_source_equalities"] = changed_equalities(plant, alternate)
            assert record["changed_source_equalities"] > 0
        records.append(record)
    info = {"surveys": surveys, "source_bank_proposals": sum(record.get("proposals", 0) for record in records)}
    sc.write(REPORT, {"challenge_pin": pin, **info, "witnesses": records, "packets": grades["survey"]})
    return info


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "solve", "verify"))
    args = parser.parse_args()
    sc.run_stage(f"directional_{args.stage}", {"prepare": prepare, "solve": solve, "verify": verify}[args.stage])
