"""Certify accuracy floors that the frozen timing objective cannot attain."""

from collections import Counter
from fractions import Fraction
from math import ceil, comb
from statistics import median
import subprocess
from time import process_time
import warnings

import numpy as np
from scipy.optimize import OptimizeWarning

from study import BULK, LENGTHS, N, PAIRS, RESULTS, SCALE, load, models, predictive_parts
from study import save, sha, total_cpu, utc
from opportunity import Opportunities
from replay import group_edges, replay_parts, train_bank
from optimize import Catalog, lp_bound


CELL_CPU = 6


def encoded_roster(roster):
    codes = [-1] * N
    assert sorted(map(len, roster)) == [3] * 25 + [4, 4]
    for i, block in enumerate(roster):
        for glyph in block:
            assert codes[glyph] == -1
            codes[glyph] = i
    assert -1 not in codes
    return codes


def weight_vectors(bodies, opp, bank, literal_bank, seen):
    main = [predictive_parts(b, opp, bank) for b in bodies]
    weights = np.rint(SCALE * (sum(p[0] for p in main) + sum(p[1] for p in main))).astype(np.int64)
    independent = [replay_parts(b, literal_bank, opp, seen) for b in bodies]
    replayed = np.rint(SCALE * (sum(p[0] for p in independent) + sum(p[1] - p[2] for p in independent))).astype(np.int64)
    assert np.array_equal(weights, replayed)
    return weights


def bound_cell(catalog, scores, target_edges, target, fixed_menu, feasible):
    start = process_time()
    menu = [set(v) for v in fixed_menu]
    certificate, scans = lp_bound(catalog, menu, scores, target_edges, target, start + CELL_CPU - .15)
    elapsed = process_time() - start
    separates = certificate is not None and certificate["upper"] < feasible and elapsed <= CELL_CPU
    return {"floor": target, "cpu_seconds": elapsed, "scans": scans,
            "certificate": certificate, "status": "excluded" if separates else "UNKNOWN"}


def audit_certs(tasks):
    if not tasks:
        return 0
    args = []
    expected = []
    for item, codes, weights in tasks:
        cert = item["certificate"]
        operands = [cert["lambda"], cert["floor"], *cert["size_prices"], *codes, *cert["label_prices"], *weights]
        args.append(" ".join(map(str, operands)))
        expected.append([comb(N, 3), comb(N, 4), cert["upper"]])
    child = subprocess.run([str(BULK / "price_check")], input="\n".join([str(len(args)), *args]) + "\n",
                           capture_output=True, check=True, text=True, timeout=30)
    assert [list(map(int, row.split())) for row in child.stdout.splitlines()] == expected
    return len(tasks)


def test_language(training, held, selected, grades, cal, opp, catalog, seen):
    bank = models(cal)
    literal = train_bank(cal)
    args = []
    rows = []
    baseline = Fraction(median(row["metrics"]["slipped"]["order"]["tp"] for row in grades)) / 4
    target = ceil(baseline + Fraction(87, 10))
    for tr, ho, fit, grade in zip(training, held, selected, grades, strict=True):
        assert tr["index"] == ho["index"] == fit["index"] == grade["index"]
        assert fit["status"] == grade["status"] == "complete"
        bodies = tr["bodies"]["slipped"]
        weights = weight_vectors(bodies, opp, bank, literal, seen)
        truth = ho["pools"]
        assert all(truth == roster for roster in ho["truth"]["slipped"])
        fixed = {k: v["groups"] for k, v in fit["picks"]["slipped"].items()}
        fixed["truth"] = truth
        table = dict(zip(PAIRS, map(int, weights), strict=True))
        true_edges = group_edges(truth)
        scores = {k: sum(table[edge] for edge in group_edges(v)) for k, v in fixed.items()}
        assert scores["timing"] == fit["picks"]["slipped"]["timing"]["score"]
        baseline_edges = len(group_edges(fixed["order"]) & true_edges)
        assert 4 * baseline_edges == grade["metrics"]["slipped"]["order"]["tp"]
        feasible = max(scores.values())
        column_scores = catalog.objective_rows(weights)
        truth_array = np.array([edge in true_edges for edge in PAIRS], dtype=np.int64)
        column_edges = catalog.objective_rows(truth_array)
        codes = encoded_roster(truth)
        menu = catalog.seed(column_scores, fixed["timing"])
        for columns, true_cols, order_cols in zip(menu, catalog.indices(truth), catalog.indices(fixed["order"]), strict=True):
            columns.update(true_cols)
            columns.update(order_cols)
        floors = [f for f in dict.fromkeys((target, target - 6, target + 8, baseline_edges + 9)) if 1 <= f <= 87]
        cells = []
        for floor in floors:
            cell = bound_cell(catalog, column_scores, column_edges, floor, menu, feasible)
            if cell["certificate"] is not None:
                assert cell["certificate"]["upper"] >= scores["truth"]
                args.append((cell, codes, weights))
            cells.append(cell)
        upper = min([87, *(c["floor"] - 1 for c in cells if c["status"] == "excluded")])
        rows.append({"index": tr["index"], "baseline_edges": baseline_edges, "roster_scores": scores,
                     "timing_lower_bound": feasible, "timing_true_edge_upper": upper, "cells": cells})
        print("objective-bound", tr["index"], upper, len(cells), flush=True)
    checked = audit_certs(args)
    ceiling = Fraction(median(row["timing_true_edge_upper"] for row in rows))
    flags = Counter(cell["status"] for row in rows for cell in row["cells"])
    summaries = {"target_floor": target, "baseline_median_edges": float(baseline),
                 "timing_global_median_edge_ceiling": float(ceiling),
                 "timing_global_median_f1_gain_ceiling": float((ceiling - baseline) / 87),
                 "median_gain_ruled_out": ceiling < baseline + Fraction(87, 10),
                 "floor_statuses": dict(flags), "integer_bounds_checked": checked,
                 "q_excluded": sum(c["floor"] == target and c["status"] == "excluded"
                                   for r in rows for c in r["cells"]),
                 "paired_floor_excluded": sum(c["floor"] == r["baseline_edges"] + 9 and c["status"] == "excluded"
                                              for r in rows for c in r["cells"])}
    return {"rows": rows, "summary": summaries}


def main():
    warnings.filterwarnings("ignore", category=OptimizeWarning, message="Unrecognized options detected.*")
    started, cpu = utc(), total_cpu()
    draw = load(RESULTS / "draw.json")["commitments"]
    assert draw == {p.name: sha(p) for p in (RESULTS / "calibration.json", BULK / "training.json", BULK / "held.json")}
    train, held, cal = [load(p) for p in (BULK / "training.json", BULK / "held.json", RESULTS / "calibration.json")]
    primary = load(RESULTS / "primary.json")
    assert primary["selection_sha256"] == sha(RESULTS / "selection.json")
    pick = load(RESULTS / "selection.json")["tickets"]
    opp = Opportunities(max(LENGTHS))
    catalog = Catalog()
    seen = set()
    report = {}
    for language in train:
        print("objective-bound", language, flush=True)
        report[language] = test_language(train[language], held[language], pick[language], primary["rows"][language],
                                         cal[language], opp, catalog, seen)
    payload = {"utc_started": started, "utc_finished": utc(), "cpu_seconds": total_cpu() - cpu,
               "proved_with_complete_column_catalogs": {3: comb(N, 3), 4: comb(N, 4)},
               "scores_replayed": len(train) * 24, "exact_rows_rechecked": len(seen), "languages": report}
    save(RESULTS / "objective_bound.json", payload)
    print({k: v["summary"] for k, v in report.items()}, flush=True)


if __name__ == "__main__":
    main()
