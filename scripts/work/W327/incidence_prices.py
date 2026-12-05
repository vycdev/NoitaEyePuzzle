"""Full integer certificates for unresolved incidence population objectives."""

from math import fsum
from time import process_time

import numpy as np

from audit import group_edges, objective
from bench import BULK, LENGTHS, PAIR_ID, PAIRS, RESULTS, load, pool_id, save, utc
from incidence import CLASSES, trained
from optimize import Catalog, cell, check_bounds, lp_bound
import optimize
from population import expected, rates

SCALE = 100_000_000
# Two partitions can each round as many as 87 independent pair terms.
ALLOWANCE = 88
CASES = (
    ("flat_iid", "empirical", "joint"),
    ("english_iid", "population", "rate"), ("english_iid", "population", "joint"),
    ("english_iid", "empirical", "rate"), ("english_iid", "empirical", "joint"),
)


def fold_pair_weights(source, widths, calibration, law, route):
    bank, y, pools = rates(widths, source["probabilities"], max(LENGTHS), route)
    first = expected(bank, LENGTHS[:5])
    if calibration == "empirical":
        model, _ = trained("flat" if source["label"] == "flat_iid" else "english")
        bins = model["intensity"]
        rate = model["mean_events"]
    else:
        all_gaps = expected(bank, LENGTHS)
        bins = np.array([all_gaps[~y].sum(axis=0), all_gaps[y].sum(axis=0)]) / CLASSES[:, None]
        rate = bins.sum(axis=1)
    if law == "joint":
        weight = first @ np.log(bins[1] / bins[0])
    else:
        weight = first.sum(axis=1) * np.log(rate[1] / rate[0])
    return weight, y, pools


def swapped(pools):
    p = [list(g) for g in pools]
    a, b = p[0].pop(0), p[1].pop(0)
    p[0].insert(0, b)
    p[1].insert(0, a)
    return p


def certify_wrong(fit, pools, a, b):
    selected = group_edges(fit["groups"])
    origin = group_edges(pools)
    gains = []
    for weights in (a, b):
        positive = fsum(float(weights[PAIR_ID[x, y]]) for x, y in selected - origin)
        negative = fsum(float(weights[PAIR_ID[x, y]]) for x, y in origin - selected)
        gains.append(positive - negative)
    assert min(gains) > 0 and abs(gains[0] - gains[1]) < 1e-10
    return gains


def competitor(catalog, weights, truth, true_edges, witness):
    start = process_time()
    fallback = swapped(truth)
    assert group_edges(fallback) != true_edges
    scores = catalog.objective_rows(np.asarray(weights))
    starting = catalog.seed(scores, witness)
    for admissible, seeds in zip(starting, catalog.indices(fallback)):
        admissible.update(seeds)
    pair_values = np.fromiter((p not in true_edges for p in PAIRS), dtype=np.int64)
    wrong = catalog.objective_rows(pair_values)
    bound, scans = lp_bound(catalog, starting, scores, wrong, 1, start + 20)
    return {"cert": bound, "scans": scans, "cpu_seconds": process_time() - start,
            "strict_rounding_margin": None if bound is None else objective(truth, dict(zip(PAIRS, weights))) - bound["upper"]}


def verify_complement(certificates):
    from subprocess import run

    listings = []
    answer = []
    for payload in certificates:
        cert, pools, weights = payload
        owners = pool_id([list(p) for p in pools]).tolist()
        assert cert["floor"] == 1 and cert["lambda"] >= 0
        # Put the false-edge bonus directly in the weights given to the checker.
        # Compare its unreduced upper bound before deducting the one-edge floor.
        amended = [w + cert["lambda"] * int(owners[x] != owners[y]) for w, (x, y) in zip(weights, PAIRS)]
        values = [0, 0, *cert["size_prices"], *owners, *cert["label_prices"], *amended]
        listings.append(" ".join(map(str, values)))
        answer.append([91881, 1837620, cert["upper"] + cert["lambda"]])
    if not listings:
        return 0
    data = str(len(listings)) + "\n" + "\n".join(listings) + "\n"
    child = run([str(BULK / "price_check")],
                input=data, text=True, capture_output=True, check=True, timeout=30)
    assert [list(map(int, row.split())) for row in child.stdout.splitlines()] == answer
    return len(answer)


def main():
    start = utc()
    original = load(RESULTS / "population.json")
    incidence = load(RESULTS / "incidence_population.json")
    laws = {x["label"]: x for x in original["source_laws"]}
    widths = load(RESULTS / "calibration.json")["widths"]
    optimize.ROUNDS = 30
    optimize.ADDED_COLUMNS = 192
    catalog = Catalog()
    rows, fit_inputs, fit_truth = [], [], []
    complementary = []
    for source, calibration, law in CASES:
        assert incidence["cells"][source][f"{calibration}_{law}"]["status"] == "unknown"
        a, y, pools = fold_pair_weights(laws[source], widths, calibration, law, "closed")
        b, y2, pools2 = fold_pair_weights(laws[source], widths, calibration, law, "state")
        assert pools == pools2 and np.array_equal(y, y2)
        assert np.max(np.abs(a - b)) < 1e-11
        w = np.rint(a * SCALE).astype(np.int64)
        assert np.array_equal(w, np.rint(b * SCALE).astype(np.int64))
        weights = w.tolist()
        fit = cell(catalog, weights, pools, pools, 0, 25)
        record = {"source": source, "calibration": calibration, "law": law, "raw": fit}
        initial = fit["planted_score"]
        improvement = fit["score"] - initial
        upper = fit["cert"]["upper"] - initial if fit["cert"] is not None else None
        record["lower_improvement"] = improvement
        record["upper_improvement"] = upper
        if improvement > ALLOWANCE:
            record["status"] = "wrong_maximum"
            record["unrounded_gains"] = certify_wrong(fit, pools, a, b)
        elif upper is not None and upper <= ALLOWANCE:
            restricted = competitor(catalog, weights, pools, group_edges(pools), fit["groups"])
            record["alternatives"] = restricted
            if restricted["cert"] is not None:
                complementary.append((restricted["cert"], pools, weights))
            record["status"] = ("unique_planted" if (restricted["strict_rounding_margin"] or 0) > ALLOWANCE
                                else "planted_within_rounding_bound")
        else:
            record["status"] = "unknown"
        rows.append(record)
        fit_inputs.append({"gap": weights})
        fit_truth.append({"pools": [list(p) for p in pools]})
        print(source, calibration, law, record["status"], improvement, upper, flush=True)
    total = check_bounds([{"cells": {"population": r["raw"]}} for r in rows], fit_inputs, fit_truth)
    total += verify_complement(complementary)
    save(RESULTS / "incidence_prices.json", {"utc_started": start, "utc_finished": utc(), "rows": rows,
                                            "independent_certificates": total, "score_scale": SCALE,
                                            "rounding_and_numeric_allowance": ALLOWANCE})


if __name__ == "__main__":
    main()
