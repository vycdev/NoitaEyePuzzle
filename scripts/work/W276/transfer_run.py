"""Calibrate and evaluate W276's common-rotation follow-up."""

import argparse
import json
import time
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

from model import ARMS, BOOK, BULK, Capped, DOSES, KINDS, RESULTS, make_case, source_runes
from panel import sha256
from rotation import transfer_score
from score import additive_certificate, encoded, known_source_fold, pair_scores

CALIBRATION = "W276|transfer|cal"
HOLDOUT = "W276|transfer|hold"
CAL_LAYOUTS = 120
HOLD_LAYOUTS = 48
ORDER = 117
METHODS = ("rotation", "phase", "pooled")
NULL_KINDS = ("dose0", "histogram", "stationary")
NULL_GROUPS = tuple(f"{kind}/{arm}" for kind in NULL_KINDS for arm in ARMS)


def freeze_hashes():
    here = Path(__file__).resolve().parent
    primary = RESULTS / "calibration.json"
    return {
        path.name: sha256(path) for path in [BOOK, primary, BULK / "transfer_protocol.md",
                                           *(here / name for name in (
                                               "model.py", "score.py", "rotation.py", "transfer_run.py"
                                           ))]
    }


def dump(handle, value):
    handle.write(json.dumps(value, separators=(",", ":"), sort_keys=True) + "\n")


def save(path, value):
    with path.open("x", encoding="utf-8") as handle:
        dump(handle, value)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def scores(packet):
    score, offset, phases = transfer_score(packet)
    base = pair_scores(packet)
    return {"rotation": encoded(score), "phase": base["phase"], "pooled": base["pooled"]}, offset, phases


def calibration():
    begun = time.perf_counter()
    runes = source_runes()
    hashes = freeze_hashes()
    banks = {group: [] for group in NULL_GROUPS}
    caps = []
    bulk = BULK / "transfer_cal.jsonl"
    with bulk.open("x", encoding="utf-8") as plants:
        for index in range(CAL_LAYOUTS):
            try:
                case, _ = make_case(runes, CALIBRATION, index, (range(1, 17), "whole"))
            except Capped as limit:
                caps.append({"index": index, "reason": str(limit)})
                continue
            dump(plants, case)
            for group in NULL_GROUPS:
                kind, arm = group.split("/")
                values, offset, phases = scores(case["packets"][kind][arm])
                banks[group].append({"index": index, "scores": values, "offset": offset, "phases": phases})

    group_cutoffs = {}
    cutoffs = {}
    if not caps:
        for group, bank in banks.items():
            group_cutoffs[group] = {
                method: sorted(Fraction(*row["scores"][method]) for row in bank)[ORDER - 1]
                for method in METHODS
            }
        cutoffs = {method: encoded(max(row[method] for row in group_cutoffs.values())) for method in METHODS}
    save(RESULTS / "transfer_calibration.json", {
        "banks": banks, "caps": caps, "cutoffs": cutoffs, "namespace": CALIBRATION,
        "group_cutoffs": {group: {k: encoded(v) for k, v in row.items()} for group, row in group_cutoffs.items()},
        "order_statistic": ORDER, "bulk_sha256": sha256(bulk), "inputs_sha256": hashes,
        "seconds": time.perf_counter() - begun,
    })
    print(f"Calibration cutoffs {cutoffs}; caps {len(caps)}", flush=True)


def calls(values, cutoffs):
    return {method: values[method] is not None and Fraction(*values[method]) > cutoff
            for method, cutoff in cutoffs.items()}


def holdout():
    begun = time.perf_counter()
    calibration_path = RESULTS / "transfer_calibration.json"
    cal = read(calibration_path)
    if cal["caps"]:
        raise SystemExit("UNKNOWN: incomplete transfer calibration")
    assert cal["inputs_sha256"] == freeze_hashes()
    cutoffs = {name: Fraction(*value) for name, value in cal["cutoffs"].items()}
    primary = {name: Fraction(*value) for name, value in read(RESULTS / "calibration.json")["cutoffs"].items()}
    runes = source_runes()
    summaries = defaultdict(Counter)
    caps = []
    bulk = BULK / "transfer_hold.jsonl"
    rows_path = RESULTS / "transfer_cases.jsonl"
    with bulk.open("x", encoding="utf-8") as plants, rows_path.open("x", encoding="utf-8") as rows:
        for index in range(HOLD_LAYOUTS):
            pool = range(17, 34) if index % 24 < 12 else range(34, 51)
            try:
                case, source_by_arm = make_case(runes, HOLDOUT, index, (pool, "last_third"))
            except Capped as limit:
                caps.append({"index": index, "reason": str(limit)})
                continue
            dump(plants, case)
            for kind in KINDS:
                for arm in ARMS:
                    packet = case["packets"][kind][arm]
                    values, offset, phases = scores(packet)
                    fresh_calls = calls(values, cutoffs)
                    primary_calls = calls(values, primary)
                    row = {"index": index, "kind": kind, "arm": arm, "scores": values, "offset": offset,
                           "phases": phases, "calls": fresh_calls, "primary_calls": primary_calls}
                    summary = summaries[f"{kind}/{arm}"]
                    summary["n"] += 1
                    summary.update({name: int(call) for name, call in fresh_calls.items()})
                    summary.update({f"primary_{name}": int(call) for name, call in primary_calls.items()})
                    summary["rotation_only"] += fresh_calls["rotation"] and not primary_calls["phase"]
                    summary["original_phase_only"] += primary_calls["phase"] and not fresh_calls["rotation"]
                    if kind.startswith("dose"):
                        dose = int(kind[4:])
                        source = source_by_arm[arm]
                        row["additive_fold"] = additive_certificate(source, packet)
                        row["permutation_fold"] = known_source_fold(source, list(map(tuple, packet)))
                        summary["exact_fold_additive"] += row["additive_fold"]["minimum_errors"] == 0
                        summary["exact_fold_permutation"] += "period_17_chart" in row["permutation_fold"]
                        if dose:
                            overlap = len(set(phases).intersection(case["phase_order"][:dose]))
                            right_offset = offset == case["delta"]
                            row.update({"right_offset": right_offset, "phase_overlap": overlap})
                            summary["right_offset"] += right_offset
                            summary["overlap_total"] += overlap
                            summary["perfect_four"] += right_offset and overlap == 4
                    dump(rows, row)

    def qualified(method):
        return all(summaries[group]["n"] == HOLD_LAYOUTS and summaries[group][method] <= 4
                   for group in NULL_GROUPS) and all(
            summaries[f"dose{dose}/{arm}"]["n"] == HOLD_LAYOUTS
            and summaries[f"dose{dose}/{arm}"][method] >= 36
            for dose in (4, 8) for arm in ARMS
        )

    save(RESULTS / "transfer_holdout.json", {
        "caps": caps, "summary": summaries, "qualification": {method: qualified(method) for method in METHODS},
        "calibration_sha256": sha256(calibration_path), "bulk_sha256": sha256(bulk),
        "cases_sha256": sha256(rows_path), "namespace": HOLDOUT, "seconds": time.perf_counter() - begun,
    })
    for group, summary in summaries.items():
        print(group, dict(summary), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("calibration", "holdout"))
    {"calibration": calibration, "holdout": holdout}[parser.parse_args().stage]()
