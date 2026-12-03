"""Find the exact joint endpoint frontier and test in-bucket overhangs."""

import argparse
from collections import Counter
from itertools import product

import boundary_screen as sc
from audit import endpoint_ranges, literal_source, mask_contains, mismatch_counts
from scripts.work.W154.replay import coordinate_graph, graph_summary, within
from witnesses import changed_equalities, complete, rows_from_jsonl

DECLARATIONS = sc.WORK / "frontier_challenges.json"
GRADE = sc.WORK / "frontier_grade.json"
SOLVED = sc.WORK / "frontier_solved.jsonl"
FRONTIER = sc.RESULTS / "frontier.json"
CERTIFICATES = sc.RESULTS / "in_bucket_overhangs.json"


def side_menu(tract):
    return [window for window in sc.plant_menu() if window[1] - window[0] == tract[1] - tract[0]]


def envelops(first, second):
    return within(first[0], second[0]) and within(first[1], second[1])


def maximize(pairs):
    ordered = sorted(pairs, key=lambda pair: (-sum(window[2] for window in pair), pair))
    maximal = []
    for pair in ordered:
        if not any(envelops(pair, other) for other in maximal):
            maximal.append(pair)
    return sorted(maximal)


def union_frontier(rows, periods, tracts, chart, source):
    menus = [side_menu(tract) for tract in tracts]
    slots = [sc.prior.prior.inverse_slots(row, period) for row, period in zip(rows, periods)]
    def union_state(windows):
        state = sc.prior.prior.Closure(83)
        for leg, (a, b, width) in enumerate(windows, 1):
            state.add_copy(slots[0][a:a + width], slots[leg][b:b + width], (0, width), 0)
        return state.summarize()["rejected"]

    all_edges = ({}, {})
    individual = []
    for leg, menu in enumerate(menus):
        surviving = 0
        for window in menu:
            pair = [None, None]
            pair[leg] = window
            edges, _ = coordinate_graph(rows, periods, pair, chart)
            survives = not graph_summary(edges)["rejected"]
            primary = list(pair)
            primary[1 - leg] = sc.prior.EMPTY
            assert survives == (not union_state(primary))
            all_edges[leg][window] = edges[leg]
            surviving += survives
        individual.append(surviving)

    first, second = menus
    original = tuple(map(tuple, tracts))
    surviving = set()
    wrong_overhangs = 0
    for pair in product(first, second):
        result = not union_state(pair)
        graph_result = not graph_summary([all_edges[0][pair[0]], all_edges[1][pair[1]]])["rejected"]
        assert result == graph_result
        if result:
            surviving.add(pair)
            mismatches = mismatch_counts(source, pair)
            wrong_overhangs += any(piece != actual and within(actual, piece) and unequal
                                   for actual, piece, unequal in zip(original, pair, mismatches))
    assert original in surviving
    frontier = maximize(surviving)
    reconstructed = {pair for pair in product(*menus) if any(envelops(pair, other) for other in frontier)}
    assert surviving == reconstructed
    extensions = []
    for pair in surviving:
        for leg, (truth_window, proposal) in enumerate(zip(original, pair)):
            if (pair[1 - leg] == original[1 - leg] and proposal != truth_window
                    and within(truth_window, proposal) and mismatch_counts(source, pair)[leg]):
                extensions.append((proposal[2] - truth_window[2], leg, proposal, pair))
    choices = [sorted({pair[leg] for pair in surviving}) for leg in range(2)]
    record = {"tested": len(first) * len(second), "width_12_to_18": [len(first), len(second)],
              "individual_survivors": individual, "joint_survivors": len(surviving),
              "strict_literal_overhang_pairs": wrong_overhangs, "one_leg_extensions": len(extensions),
              "frontier": frontier, "projections": choices,
              "ranges": [endpoint_ranges(windows) for windows in choices]}
    return record, min(extensions)[-1] if extensions else None


def prepare():
    rows_by_id = {packet["id"]: packet["rows"] for packet in sc.read(sc.PUBLIC)}
    sealed = {packet["id"]: packet for packet in sc.read(sc.SEALED)["packets"]}
    outcomes = {packet["id"]: packet for packet in sc.read(sc.RESULTS / "evaluation.json")["packets"]}
    declarations, grades, records = [], [], []
    for truth in sc.read(sc.TRUTH)["packets"]:
        if truth["arm"] != "two":
            continue
        packet_id = truth["id"]
        rows = rows_by_id[packet_id]
        periods = sc.PERIODS[truth["tuple_index"]]
        chart = tuple(map(tuple, truth["chart"]))
        source = literal_source(rows, periods, chart)
        tracts = truth["tracts"]
        record, extension = union_frontier(rows, periods, tracts, chart, source)
        records.append({"id": packet_id, "tracts": tracts, "tuple": periods, **record})
        chosen = outcomes[packet_id]["by_mode"]["hinted"]
        selected = chosen["selected"]
        actual_wrong = (all(chosen["shifts"]) and not all(chosen["contained"])
                        and any(chosen["mismatches"]) and truth["tuple_index"] in chosen["survivors"]["union"])
        for arm, pair in enumerate((extension, selected if actual_wrong else None)):
            if pair is None:
                continue
            assert all(mask_contains(window, "hinted") for window in pair)
            assert any(mismatch_counts(source, pair))
            option_sets = sealed[packet_id]["options"]
            aliased = [any(window == list(span) and setting == truth["tuple_index"]
                           for _, _, window, setting in options) for span, options in zip(pair, option_sets)]
            declarations.append({"id": packet_id, "arm": arm, "rows": rows, "periods": periods, "windows": pair})
            grades.append({"id": packet_id, "arm": arm, "truth_windows": tracts, "alias_eligible_at_true_tuple": aliased,
                           "mismatches": mismatch_counts(source, pair)})
    sc.write(DECLARATIONS, declarations)
    sc.write(GRADE, {"pin": sc.digest(DECLARATIONS), "grades": grades})
    counts = {"packets": len(records), "tested": sum(item["tested"] for item in records),
              "all_truths_survive": True,
              "multiple_joint_survivors": sum(item["joint_survivors"] > 1 for item in records),
              "has_strict_literal_overhang": sum(bool(item["strict_literal_overhang_pairs"]) for item in records),
              "has_one_leg_extension": sum(bool(item["one_leg_extensions"]) for item in records),
              "declarations": dict(Counter(case["arm"] for case in declarations))}
    sc.write(FRONTIER, {**counts, "packets_detail": records})
    return counts


def solve():
    declarations = sc.read(DECLARATIONS)
    pin = sc.digest(DECLARATIONS)
    existing = rows_from_jsonl(SOLVED)
    assert len(existing) <= len(declarations)
    assert all(r["pin"] == pin and r["id"] == c["id"] and r["arm"] == c["arm"]
               for r, c in zip(existing, declarations))
    for case in declarations[len(existing):]:
        packet_id = case["id"]
        arm = case["arm"]
        result = complete(case, 202612031782000 + 1000 * arm + packet_id,
                          202612031784000 + 1000 * arm + packet_id)
        sc.append(SOLVED, {"pin": pin, "arm": arm, **result})
    return {"completed": len(declarations)}


def verify():
    declarations = sc.read(DECLARATIONS)
    grades = sc.read(GRADE)
    pin = sc.digest(DECLARATIONS)
    assert pin == grades["pin"] and len(grades["grades"]) == len(declarations)
    solved = rows_from_jsonl(SOLVED)
    truths = {packet["id"]: packet for packet in sc.read(sc.TRUTH)["packets"]}
    records = []
    counts = [Counter(), Counter()]
    for idx, (case, grade) in enumerate(zip(declarations, grades["grades"])):
        arm, packet_id = case["arm"], case["id"]
        assert arm == grade["arm"] and packet_id == grade["id"]
        rows, periods, windows = case["rows"], case["periods"], case["windows"]
        plant = literal_source(rows, periods, truths[packet_id]["chart"])
        assert all(mask_contains(window, "hinted") for window in windows)
        assert mismatch_counts(plant, windows) == grade["mismatches"] and any(grade["mismatches"])
        if arm == 0:
            assert all(window[2] <= 18 for window in windows)
            assert sum(window != actual for window, actual in zip(windows, grade["truth_windows"])) == 1
            assert all(within(actual, window) for window, actual in zip(windows, grade["truth_windows"]))
        found = solved[idx] if idx < len(solved) else {"status": "unrun"}
        record = {"case": case, **grade, **found}
        if idx < len(solved):
            assert found["pin"] == pin and found["id"] == packet_id and found["arm"] == arm
        if found["status"] == "witness":
            source = literal_source(rows, periods, found["chart"])
            assert not any(mismatch_counts(source, windows))
            bank = set().union(*map(set, source))
            assert len(bank) == found["support"] <= 27
            record["changed_source_equalities"] = changed_equalities(plant, source)
            assert record["changed_source_equalities"] > 0
        counts[arm][found["status"]] += 1
        records.append(record)
    summary = {"counts": counts, "proposals": sum(record.get("proposals", 0) for record in records),
               "audit_count": sum(record.get("audits", 0) for record in records)}
    sc.write(CERTIFICATES, {**summary, "declaration_pin": pin, "records": records})
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "solve", "verify"))
    args = parser.parse_args()
    sc.run_stage(f"frontier_{args.stage}", {"prepare": prepare, "solve": solve, "verify": verify}[args.stage])
