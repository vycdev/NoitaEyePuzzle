"""Seek legal alternate charts for false copy boundaries on sealed synthetic packets."""

import argparse
import json
import signal
from collections import Counter
from itertools import combinations
from pathlib import Path
from time import perf_counter

import register as run
from coverage import MENU
from phase import phase_protocol, physical_wires
from joint import complete_chart, literal_verify, solve_chart
from source_bank import anneal, coordinate_problem, starting_digits
from scripts.work.W103.replay import reencode


TITLE = "### Follow-up 6 — Test whether overhangs admit a second legal source"
DECLARATIONS = run.WORK / "boundary_cases.json"
GRADE = run.WORK / "boundary_grade.json"
BASE = run.ROOT / "results/work/W154"
BATCH = 6


def decode(rows, periods, chart):
    source = []
    for row, period in zip(rows, periods):
        wire = physical_wires(period, 0)
        decoded = [[None] * 3 for _ in row]
        for label, slots in zip(row, wire):
            for digit, (pos, axis) in zip(chart[label], slots):
                assert decoded[pos][axis] is None
                decoded[pos][axis] = digit
        assert all(cell is not None for word in decoded for cell in word)
        source.append([tuple(word) for word in decoded])
    return source


def mismatch_counts(source, windows):
    counts = []
    for row, (a, b, width) in enumerate(windows, 1):
        counts.append(sum(x != y for x, y in zip(source[0][a:a + width], source[row][b:b + width])))
    return counts


def intersect(candidate, genuine):
    a, b, width = candidate
    true_a, true_b, true_width = genuine
    assert b - a == true_b - true_a
    start = max(a, true_a)
    end = min(a + width, true_a + true_width)
    assert end > start
    return (start, start + b - a, end - start)


def prepare():
    rows_by_id = {packet["id"]: packet["rows"] for packet in run.read(run.WORK / "coverage_public.json")}
    truths_by_id = {packet["id"]: packet for packet in run.read(run.WORK / "coverage_truth.json")}
    scored = run.read(BASE / "coverage_packets.json")
    eligible = []
    for entry in scored:
        if entry["stratum"] != "varied" or entry["arm"] != "two":
            continue
        if entry["true_idx"] not in entry["survivors"]["union"]:
            continue
        if (all(leg["selected"] and leg["correct_shift"] for leg in entry["legs"])
                and not all(leg["correct"] for leg in entry["legs"])):
            eligible.append(entry)
    selected = sorted(eligible, key=lambda x: x["seed"])[:24]
    cases = []
    truth = []
    for index, entry in enumerate(selected):
        i = entry["id"]
        periods = MENU[entry["true_idx"]]
        rows = rows_by_id[i]
        chart = truths_by_id[i]["chart"]
        plant = decode(rows, periods, chart)
        assert plant == [list(map(tuple, row)) for row in truths_by_id[i]["source"]]
        spans = [leg["selected"][2] for leg in entry["legs"]]
        clipped = [intersect(proposed, genuine) for proposed, genuine in zip(spans, entry["tracts"])]
        assert not any(mismatch_counts(plant, clipped))
        cases.append({"index": index, "id": i, "seed": entry["seed"], "rows": rows,
                      "periods": periods, "windows": [spans, clipped]})
        truth.append({"id": i, "source": plant, "mismatches": mismatch_counts(plant, spans)})
    pins = {"coverage_packets_sha256": run.digest(BASE / "coverage_packets.json"),
            "protocol_sha256": phase_protocol(TITLE)}
    run.write(DECLARATIONS, {"pins": pins, "eligible": len(eligible), "cases": cases})
    run.write(GRADE, {"declarations_sha256": run.digest(DECLARATIONS), "truth": truth})
    return {"eligible": len(eligible), "selected": len(cases),
            "literal_overhang_mismatches": sum(any(t["mismatches"]) for t in truth)}


def solve_one(case, arm):
    started = perf_counter()
    rows = tuple(map(tuple, case["rows"]))
    periods = tuple(case["periods"])
    windows = case["windows"][arm]
    index = case["index"]
    used, output_terms, source_terms = coordinate_problem(rows, periods, windows, 0, (1, 2))
    state, triples, moves = solve_chart(output_terms, 5, 2026120318100 + 2 * index + arm)
    record = {"index": index, "arm": arm, "chart_status": state, "chart_moves": moves}
    if state != "chart":
        return {**record, "status": state, "certificate": triples, "seconds": perf_counter() - started}
    initial = complete_chart(used, triples)
    starting_support = literal_verify(rows, periods, initial, windows, 0, (1, 2))
    colors = starting_digits(used, output_terms, initial)
    best, support, proposals, audits = anneal(output_terms, source_terms, colors,
                                              2026120318200 + 2 * index + arm)
    chart = complete_chart(used, [tuple(best[pos] for pos in term) for term in output_terms])
    assert literal_verify(rows, periods, chart, windows, 0, (1, 2)) == support
    return {**record, "status": "witness" if support <= 27 else "UNKNOWN",
            "best_chart": chart, "support": support, "starting_support": starting_support,
            "proposals": proposals, "audits": audits, "seconds": perf_counter() - started}


def batch_path(batch):
    return BASE / f"boundary_batch_{batch}.json"


def solve(batch):
    declarations = run.read(DECLARATIONS)
    assert declarations["pins"]["protocol_sha256"] == phase_protocol(TITLE)
    step = BATCH * batch
    results = []
    cases = declarations["cases"][step:step + BATCH]
    for case in cases:
        for arm in (0, 1):
            results.append(solve_one(case, arm))
    run.write(batch_path(batch), {"declarations_sha256": run.digest(DECLARATIONS), "results": results})
    return {"batch": batch, "pairs": len(cases), "witnesses": sum(r["status"] == "witness" for r in results),
            "proposals": sum(r.get("proposals", 0) for r in results)}


def partition_changes(left, right):
    original = [tuple(cell) for row in left for cell in row]
    alternate = [tuple(cell) for row in right for cell in row]
    return sum((original[a] == original[b]) != (alternate[a] == alternate[b])
               for a, b in combinations(range(len(original)), 2))


def verify():
    public = run.read(DECLARATIONS)
    private = run.read(GRADE)
    assert private["declarations_sha256"] == run.digest(DECLARATIONS)
    assert public["pins"]["protocol_sha256"] == phase_protocol(TITLE)
    count_by_arm = [Counter(), Counter()]
    output = []
    confirmed = []
    for n, (case, expected) in enumerate(zip(public["cases"], private["truth"])):
        assert n == case["index"] and case["id"] == expected["id"]
        path = batch_path(n // BATCH)
        if not path.exists():
            for counter in count_by_arm:
                counter["unrun"] += 1
            continue
        data = run.read(path)
        assert data["declarations_sha256"] == run.digest(DECLARATIONS)
        for arm, record in enumerate(data["results"][2 * (n % BATCH):2 * (n % BATCH) + 2]):
            assert n == record["index"] and arm == record["arm"]
            count_by_arm[arm][record["status"]] += 1
            differences = None
            if record["chart_status"] == "chart":
                chart = tuple(map(tuple, record["best_chart"]))
                assert len(chart) == len(set(chart)) == 83
                assert all(len(triple) == 3 and all(0 <= digit < 5 for digit in triple) for triple in chart)
                source = decode(case["rows"], case["periods"], chart)
                assert not any(mismatch_counts(source, case["windows"][arm]))
                recovered_support = len(set().union(*map(set, source)))
                assert record["support"] == recovered_support
                assert (recovered_support <= 27) == (record["status"] == "witness")
                for row, enc, period in zip(source, case["rows"], case["periods"]):
                    assert reencode(row, period, chart) == tuple(enc)
                differences = partition_changes(expected["source"], source)
                if arm == 0 and record["status"] == "witness" and any(expected["mismatches"]):
                    assert differences > 0
                    confirmed.append(n)
            output.append({"index": n, "seed": case["seed"], "arm": arm,
                           "status": record["status"], "known_overhang_mismatches": expected["mismatches"],
                           "support": record.get("support"), "changed_partition_pairs": differences})
    verify_summary = {"counts": count_by_arm, "selected": len(public["cases"]),
                      "confirmed_overhang_witnesses": confirmed, "records": output,
                      "pins": {path.name: run.digest(path) for path in (DECLARATIONS, GRADE, Path(__file__))}}
    run.write(BASE / "boundary.json", verify_summary)
    return {key: value for key, value in verify_summary.items() if key != "records"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "solve", "verify"))
    parser.add_argument("--batch", type=int, choices=range(4))
    args = parser.parse_args()
    signal.alarm(300)
    started = perf_counter()
    if args.stage == "solve":
        assert args.batch is not None
        output = solve(args.batch)
    else:
        output = prepare() if args.stage == "prepare" else verify()
    print(json.dumps({**output, "seconds": perf_counter() - started}, indent=2))


if __name__ == "__main__":
    main()
