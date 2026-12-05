"""Fresh paired comparison of the full registry against width eight alone."""

import argparse
import json
import time

import audit
from aligned import assemble, check_pair_bindings, choice, plans, stationary_alias
from carriers import CASES
from pooled import copy_merges
from screen import GENERATED, RESULTS, brief, read_inputs, score, starts_menu, write_json

ARM_WIDTHS = ((8, 12), (8,))


def generation():
    begin = time.perf_counter()
    tapes, cuts, masks = read_inputs()
    lengths = list(map(len, tapes))
    eight = starts_menu(lengths, masks)[8]
    eligible = plans(cuts, eight)
    packets, truth = zip(*(assemble(4000 + i, eligible, eight, lengths) for i in range(CASES)))
    data = {"packets": packets, "cuts": cuts, "masks": [sorted(x) for x in masks]}
    source = write_json(GENERATED / "width_inputs.json", data)
    answer = write_json(GENERATED / "width_truth.json", truth)
    write_json(RESULTS / "width_inputs.json",
               {"sha256": source, "truth_commitment": answer,
                "feasible_tuples": len(eligible), "seconds": time.perf_counter() - begin})


def seal():
    begin = time.perf_counter()
    received = json.loads((GENERATED / "width_inputs.json").read_text())
    cuts = received["cuts"]
    masks = list(map(set, received["masks"]))
    scores = []
    for pair in received["packets"]:
        out = []
        for tapes in pair:
            menus = starts_menu(list(map(len, tapes)), masks)
            widths = []
            for arm in ARM_WIDTHS:
                rows, counts, groups, evaluated = score(tapes, cuts, {w: menus[w] for w in arm})
                item = brief(rows, groups, evaluated)
                item.update(registry=rows, selected=choice(evaluated, "common_offset"),
                            width_counts=counts)
                widths.append(item)
            out.append(widths)
        scores.append(out)
    path = GENERATED / "width_scored.json"
    h = write_json(path, scores)
    write_json(RESULTS / "width_seal.json",
               {"sha256": h, "bytes": path.stat().st_size, "seconds": time.perf_counter() - begin})


def check_audit(cuts, masks, pair, expected):
    for tapes, width_arms in zip(pair, expected):
        for widths, arm in zip(ARM_WIDTHS, width_arms):
            starts = {w: audit.allowed(masks, list(map(len, tapes)), w) for w in widths}
            rows, counts, _, evaluated = audit.inspect_packet(tapes, cuts, starts, arm)
            assert [list(x) for x in rows] == arm["registry"] and counts == arm["width_counts"]
            peak = choice(evaluated, "common_offset")
            given = arm["selected"]
            assert bool(given) == bool(peak)
            if peak:
                assert dict(given, witness=bool(given["witness"])) == peak


def grade():
    begin = time.perf_counter()
    receipts = json.loads((RESULTS / "width_inputs.json").read_text())
    hashes = json.loads((RESULTS / "width_seal.json").read_text())
    source = audit.read_bulk("width_inputs.json", receipts["sha256"])
    truth = audit.read_bulk("width_truth.json", receipts["truth_commitment"])
    sealed = audit.read_bulk("width_scored.json", hashes["sha256"])
    cuts, masks = source["cuts"], list(map(set, source["masks"]))
    records = []
    for pair, answer, scored in zip(source["packets"], truth, sealed):
        check_pair_bindings(pair, answer, masks)
        check_audit(cuts, masks, pair, scored)
        flag = answer["switch_arm"]
        good, bad = scored[flag], scored[1 - flag]
        focal, cut = answer["focal"], answer["cut"]
        native = cuts[focal]
        graded = []
        for positive, stationary in zip(good, bad):
            peak = positive["selected"]
            correct = bool(peak and peak["panel"] == focal
                           and abs(native.index(peak["cut"]) - native.index(cut)) <= 1)
            graded.append({"correct": correct, "positive": positive["common_offsets"],
                           "stationary": stationary["common_offsets"],
                           "planted_components": copy_merges(positive["registry"], answer)["all"]})
        records.append({"case": answer["case"], "truth": [focal, cut, answer["main"], answer["offset"]],
                        "width_arms": graded})
    summaries = []
    for j, widths in enumerate(ARM_WIDTHS):
        correct = sum(row["width_arms"][j]["correct"] for row in records)
        false = sum(bool(row["width_arms"][j]["stationary"]) for row in records)
        separated = sum(min(row["width_arms"][j]["planted_components"]) >= 3 for row in records)
        summaries.append({"widths": widths, "correct": correct, "false": false,
                          "six_components_separated": separated, "qualified": correct >= 18 and false <= 2})
    write_json(RESULTS / "width_ablation.json",
               {"summaries": summaries, "records": records, "independent_registries": 96,
                "independent_cuts": 96 * sum(map(len, cuts)), "seconds": time.perf_counter() - begin})
    print(json.dumps(summaries))


def check_aliases():
    begin = time.perf_counter()
    receipt = json.loads((RESULTS / "width_inputs.json").read_text())
    seal = json.loads((RESULTS / "width_seal.json").read_text())
    source = audit.read_bulk("width_inputs.json", receipt["sha256"])
    truth = audit.read_bulk("width_truth.json", receipt["truth_commitment"])
    scores = audit.read_bulk("width_scored.json", seal["sha256"])
    cuts, masks = source["cuts"], list(map(set, source["masks"]))
    widths = {8: audit.allowed(masks, list(map(len, source["packets"][0][0])), 8)}
    witness_rows = []
    for pair, answer, scored in zip(source["packets"], truth, scores):
        j = answer["switch_arm"]
        tape = pair[j]
        alias = stationary_alias(tape, answer)
        audit.inspect_packet(tape, cuts, widths, scored[j][1])
        alias["calls"] = scored[j][1]["common_offsets"]
        witness_rows.append(alias)
    result = {"aliases": len(witness_rows), "called": sum(bool(x["calls"]) for x in witness_rows),
              "moved_donor_cells": sum(x["moved_donor_cells"] for x in witness_rows),
              "observed_cells": sum(x["replayed_cells"] for x in witness_rows),
              "cases": witness_rows, "seconds": time.perf_counter() - begin}
    write_json(RESULTS / "width_aliases.json", result)
    print(json.dumps({k: v for k, v in result.items() if k != "cases"}))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=("generate", "score", "grade", "aliases"))
    {"generate": generation, "score": seal, "grade": grade,
     "aliases": check_aliases}[p.parse_args().stage]()
