"""Freeze the calibration, then score the 24 held-out matched layouts."""

import argparse
import json
import time
from collections import Counter
from fractions import Fraction

from model import ARMS, BOOK, BULK, CALIBRATION, Capped, HOLDOUT, KINDS, LEGACY, RESULTS
from model import make_case, source_runes
from score import encoded, measure, pair_scores

from panel import sha256

CAL_GROUPS = (("dose0", "independent"), ("dose0", "cycle"),
              ("histogram", "independent"), ("histogram", "cycle"))
PAIR_METHODS = ("phase", "pooled")


def dump(handle, value):
    handle.write(json.dumps(value, separators=(",", ":"), sort_keys=True) + "\n")


def save(path, value):
    with path.open("x", encoding="utf-8") as handle:
        dump(handle, value)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def lines(path):
    with path.open(encoding="utf-8") as handle:
        yield from map(json.loads, handle)


def calibration():
    begun = time.perf_counter()
    runes = source_runes()
    bulk_path = BULK / "calibration.jsonl"
    records, caps = [], []
    with bulk_path.open("x", encoding="utf-8") as handle:
        for index in range(48):
            kind, arm = CAL_GROUPS[index % len(CAL_GROUPS)]
            try:
                case, _ = make_case(runes, CALIBRATION, index)
            except Capped as limit:
                caps.append({"index": index, "kind": kind, "arm": arm, "reason": str(limit)})
                continue
            row = pair_scores(case["packets"][kind][arm])
            records.append({**row, "index": index, "kind": kind, "arm": arm})
            dump(handle, case)
    cutoffs = {
        name: encoded(sorted(Fraction(*row[name]) for row in records)[45])
        for name in PAIR_METHODS
    } if not caps else {}
    save(RESULTS / "calibration.json", {
        "source_sha256": sha256(BOOK), "legacy_reference_sha256": sha256(LEGACY),
        "bulk_sha256": sha256(bulk_path), "namespace": CALIBRATION,
        "cutoffs": cutoffs, "order_statistic": 46, "records": records, "caps": caps,
        "seconds": time.perf_counter() - begun,
    })
    print(f"Calibration cases {len(records)}, cutoffs {cutoffs}, caps {caps}", flush=True)


def summarize(results):
    summaries = {}
    for row in results:
        summary = summaries.setdefault(f"{row['kind']}/{row['arm']}", {
            "n": 0, "calls_34": Counter(), "legacy_calls": {},
            "legal_additive_folds": 0, "legal_permutation_folds": 0,
            "minimum_additive_errors": [],
        })
        summary["n"] += 1
        for name, call in row["calls_34"].items():
            summary["calls_34"][name] += call
        for name, decision in row["legacy"].items():
            call = str(decision["call"]) if decision["call"] is not None else decision["decision"]
            summary["legacy_calls"].setdefault(name, Counter())[call] += 1
        if "additive_fold" in row:
            errors = row["additive_fold"]["minimum_errors"]
            summary["minimum_additive_errors"].append(errors)
            summary["legal_additive_folds"] += errors == 0
            summary["legal_permutation_folds"] += "period_17_chart" in row["permutation_fold"]
    return summaries


def qualifies(summary, method):
    return all(
        summary.get(f"dose{dose}/{arm}", {}).get("n") == 24
        and (summary[f"dose{dose}/{arm}"]["calls_34"][method] <= 2 if dose == 0
             else summary[f"dose{dose}/{arm}"]["calls_34"][method] >= 18)
        for dose in (0, 4, 8) for arm in ARMS
    )


def null_robust(summary, method):
    return all(
        summary.get(f"{kind}/{arm}", {}).get("n") == 24
        and summary[f"{kind}/{arm}"]["calls_34"][method] <= 2
        for kind in ("histogram", "stationary") for arm in ARMS
    )


def holdout():
    begun = time.perf_counter()
    cal_path = RESULTS / "calibration.json"
    cal = load(cal_path)
    if cal["caps"]:
        raise SystemExit("UNKNOWN calibration: a frozen control capped")
    assert cal["source_sha256"] == sha256(BOOK)
    assert cal["legacy_reference_sha256"] == sha256(LEGACY)
    cutoffs = {name: Fraction(*value) for name, value in cal["cutoffs"].items()}
    legacy = load(LEGACY)["references"]
    runes = source_runes()
    bulk_path = BULK / "holdout.jsonl"
    rows_path = BULK / "case_results.jsonl"
    rows, caps = [], []
    with bulk_path.open("x", encoding="utf-8") as handle, rows_path.open("x", encoding="utf-8") as output:
        for index in range(24):
            try:
                case, sources = make_case(runes, HOLDOUT, index)
            except Capped as limit:
                caps.append({"index": index, "reason": str(limit)})
                continue
            dump(handle, case)
            for kind in KINDS:
                for arm in ARMS:
                    packet = case["packets"][kind][arm]
                    row = {"index": index, "kind": kind, "arm": arm}
                    row.update(measure(packet, cutoffs, legacy, sources[arm] if kind.startswith("dose") else None))
                    dump(output, row)
                    rows.append(row)
    summary = summarize(rows)
    save(RESULTS / "holdout.json", {
        "source_sha256": sha256(BOOK), "legacy_reference_sha256": sha256(LEGACY),
        "calibration_sha256": sha256(cal_path), "bulk_sha256": sha256(bulk_path),
        "case_results_sha256": sha256(rows_path), "namespace": HOLDOUT,
        "cutoffs": cal["cutoffs"], "summary": summary, "caps": caps,
        "qualifies": {name: qualifies(summary, name) for name in PAIR_METHODS},
        "null_robust": {name: null_robust(summary, name) for name in PAIR_METHODS},
        "seconds": time.perf_counter() - begun,
    })
    for key, value in summary.items():
        print(key, value["n"], dict(value["calls_34"]), value["legacy_calls"], flush=True)
    print(f"Caps {caps}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("calibration", "holdout"))
    selected = parser.parse_args().stage
    {"calibration": calibration, "holdout": holdout}[selected]()
