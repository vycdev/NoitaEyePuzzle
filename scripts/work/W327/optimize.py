"""Full-menu integer upper bounds for the fixed W327 training objectives."""

from argparse import ArgumentParser
from itertools import chain, combinations
from math import comb
import subprocess
from time import process_time
import warnings

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, OptimizeWarning, linprog, milp
from scipy.sparse import csc_matrix

from audit import audit_fit, group_edges, objective, training_weights
from bench import BULK, N, PAIR_ID, PAIRS, RESULTS, SCALE, grade_arm, load, pool_id, save, sha, utc

WIDTHS = (3, 4)
COUNTS = np.array([comb(N, w) for w in WIDTHS])
ADDED_COLUMNS = 160
ROUNDS = 16


def highest(weights, limit):
    """Select descending weight then ascending row index, including boundary ties."""
    if len(weights) > limit:
        cutoff = np.partition(weights, len(weights) - limit)[len(weights) - limit]
        high = np.flatnonzero(weights > cutoff)
        tied = np.flatnonzero(weights == cutoff)[:limit - len(high)]
        indices = np.concatenate((high, tied))
    else:
        indices = np.arange(len(weights))
    return indices[np.lexsort((indices, -weights[indices]))]


class Catalog:
    def __init__(self):
        self.labels = [
            np.fromiter(chain.from_iterable(combinations(range(N), w)), dtype=np.int16,
                        count=int(k * w)).reshape(-1, w) for w, k in zip(WIDTHS, COUNTS)
        ]
        self.by_glyph = []
        self.edges = []
        self.codes = []
        for width, labels in zip(WIDTHS, self.labels):
            self.edges.append([PAIR_ID[labels[:, a], labels[:, b]]
                               for a, b in combinations(range(width), 2)])
            self.codes.append(labels.astype(np.int32) @ (N ** np.arange(width - 1, -1, -1)))
            stacked = labels.ravel()
            by_label = (np.argsort(stacked, kind="stable") // width).astype(np.int32)
            each = comb(N - 1, width - 1)
            self.by_glyph.append(by_label.reshape(N, each))

    def indices(self, groups):
        batches = [[], []]
        for group in groups:
            width = len(group)
            code = sum(c * N ** (width - 1 - i) for i, c in enumerate(sorted(group)))
            j = width - 3
            k = int(np.searchsorted(self.codes[j], code))
            assert self.codes[j][k] == code
            batches[j].append(k)
        return batches

    def matrices(self, batches, scores, truth_edges=None):
        row_blocks = []
        for w, labels, batch in zip(WIDTHS, self.labels, batches):
            chosen = labels[batch].astype(np.int32)
            row_blocks.append(np.column_stack([chosen, np.full(len(batch), N, dtype=np.int32)]).ravel())
        rows = np.concatenate(row_blocks)
        ends = np.cumsum(np.repeat([4, 5], [len(b) for b in batches]), dtype=np.int32)
        data = np.ones(ends[-1])
        data[ends[:len(batches[0])] - 1] = 0
        A = csc_matrix((data, rows, np.insert(ends, 0, 0)), shape=(N + 1, len(ends)))
        score = np.concatenate([r[b] for r, b in zip(scores, batches)])
        on_target = None if truth_edges is None else np.concatenate([r[b] for r, b in zip(truth_edges, batches)])
        return A, score, on_target

    def objective_rows(self, weights):
        return [sum(weights[i] for i in edges) for edges in self.edges]

    def seed(self, scores, groups):
        menu = [set(b) for b in self.indices(groups)]
        for j, cols in enumerate(self.by_glyph):
            menu[j].update(map(int, highest(scores[j], 128)))
            for group in cols:
                best = highest(scores[j][group], 2)
                menu[j].update(map(int, group[best]))
        return menu

    def bound(self, prices, scores, truth_edges, lambda_price, floor):
        violation = []
        for j, (labels, score) in enumerate(zip(self.labels, scores)):
            raw = score - sum(prices[labels[:, k]] for k in range(labels.shape[1]))
            if floor:
                raw += lambda_price * truth_edges[j]
            violation.append(raw)
        max_three, max_four = (int(r.max()) for r in violation)
        price_upper = int(prices.sum()) + 25 * max_three + 2 * max_four - lambda_price * floor
        receipt = {"label_prices": prices.tolist(), "size_prices": [max_three, max_four],
                   "lambda": lambda_price, "floor": floor, "upper": price_upper}
        return receipt, violation


def solver_options(remaining):
    return {"time_limit": min(1.5, max(0.001, remaining)), "threads": 1}


def lp_bound(catalog, menu, scores, truth_edges, floor, deadline):
    best = None
    scans = []
    end = np.r_[np.ones(N), 2]
    for _ in range(ROUNDS):
        batches = [np.array(sorted(cols), dtype=np.int32) for cols in menu]
        A, score, on_target = catalog.matrices(batches, scores, truth_edges if floor else None)
        remaining = deadline - process_time()
        if remaining <= 0:
            break
        sol = linprog(-score / SCALE, A_eq=A, b_eq=end, bounds=(0, None),
                      A_ub=None if on_target is None else -on_target[None, :],
                      b_ub=None if on_target is None else [-floor],
                      method="highs-ds", options=solver_options(remaining))
        if not sol.success:
            scans.append({"status": int(sol.status)})
            break
        y = np.rint(-sol.eqlin.marginals[:N] * SCALE).astype(np.int64)
        multiplier = max(0, round(-sol.ineqlin.marginals[0] * SCALE)) if floor else 0
        current, violation = catalog.bound(y, scores, truth_edges, multiplier, floor)
        if best is None or current["upper"] < best["upper"]:
            best = current
        approximate_slot = np.rint(-sol.eqlin.marginals[N] * SCALE)
        indexed = [[], []]
        for j, residues in enumerate(violation):
            threshold = approximate_slot if j == 1 else 0
            for k in highest(residues, ADDED_COLUMNS):
                if residues[k] <= threshold:
                    break
                if k not in menu[j]:
                    indexed[j].append(int(k))
            menu[j].update(indexed[j])
        scans.append({"status": 0, "upper": current["upper"], "added": list(map(len, indexed))})
        if not any(indexed):
            break
        if process_time() >= deadline:
            break
    return best, scans


def integer_improvement(catalog, menu, scores, cap, lower, deadline):
    if cap is not None:
        # A completion at least as good as the incumbent cannot use a column
        # costing more than the entire certified upper-minus-lower allowance.
        allowance = cap["upper"] - lower
        assert allowance >= 0
        new_bound, residual = catalog.bound(np.array(cap["label_prices"]), scores, None, 0, 0)
        assert cap == new_bound
        global_columns = [np.flatnonzero(val >= charge - allowance)
                          for val, charge in zip(residual, cap["size_prices"])]
    else:
        global_columns = None
    residual_count = None if global_columns is None else sum(map(len, global_columns))
    if global_columns is not None and residual_count <= 18_000:
        batches = global_columns
    else:
        batches = [np.array(sorted(cols), dtype=np.int32) for cols in menu]
    remaining = deadline - process_time()
    if remaining <= 0:
        return None, {"status": "cell_cap", "retained": residual_count}
    A, score, _ = catalog.matrices(batches, scores)
    end = np.r_[np.ones(N), 2]
    solved = milp(-score / SCALE, integrality=np.ones(len(score), dtype=np.int8), bounds=Bounds(0, 1),
                  constraints=LinearConstraint(A, end, end), options=solver_options(remaining))
    info = {"status": int(solved.status), "retained": residual_count, "columns_used": len(score)}
    if solved.x is None:
        return None, info
    selected = np.flatnonzero(solved.x > .5)
    groups = []
    for j, batch in enumerate(batches):
        groups += catalog.labels[j][batch[selected[selected < len(batch)]]].tolist()
        selected = selected[selected >= len(batch)] - len(batch)
    assert sorted(map(len, groups)) == [3] * 25 + [4, 4]
    assert sorted(chain.from_iterable(groups)) == list(range(N))
    return sorted(groups), info


def cell(catalog, weights, incumbent, truth, floor, limit):
    start = process_time()
    deadline = start + limit
    scores = catalog.objective_rows(np.asarray(weights))
    table = dict(zip(PAIRS, weights))
    lower = objective(incumbent, table)
    true_score = objective(truth, table)
    truth_map = group_edges(truth)
    menu = catalog.seed(scores, incumbent)
    truth_edges = None
    if floor:
        for cols, true_cols in zip(menu, catalog.indices(truth)):
            cols.update(true_cols)
        truth_edges = catalog.objective_rows(np.fromiter((p in truth_map for p in PAIRS), dtype=np.int64))
    lp_deadline = deadline - (0.0 if floor else 1.65)
    price, scans = lp_bound(catalog, menu, scores, truth_edges, floor, lp_deadline)
    record = {"original_score": lower, "planted_score": true_score,
              "lp": scans, "cert": price, "floor": floor}
    if not floor:
        better, info = integer_improvement(catalog, menu, scores, price, lower, deadline)
        if better is not None:
            value = objective(better, table)
            if value > lower:
                lower, incumbent = value, better
        record.update({"improvement": info, "groups": incumbent, "score": lower,
                       "true_edges": len(group_edges(incumbent) & truth_map)})
        if price is not None:
            assert lower <= price["upper"]
    elif price is not None:
        assert true_score <= price["upper"]
    record.update({"cpu_seconds": process_time() - start, "within_cell_cap": process_time() <= deadline})
    return record


def check_bounds(fits, weights_by_packet, truth_docs):
    arguments = []
    expected = []
    for packet, weights, truth in zip(fits, weights_by_packet, truth_docs, strict=True):
        truth_ids = pool_id(truth["pools"]).tolist()
        for k, parse in packet["cells"].items():
            cert = parse["cert"]
            if cert is None:
                continue
            weight = weights["marginal" if k == "marginal" else "gap"]
            parts = [cert["lambda"], cert["floor"], *cert["size_prices"], *truth_ids,
                     *cert["label_prices"], *weight]
            arguments.append(" ".join(map(str, parts)))
            expected.append([*COUNTS.tolist(), cert["upper"]])
    text = str(len(arguments)) + "\n" + "\n".join(arguments) + "\n"
    child = subprocess.run([str(BULK / "price_check")], input=text, capture_output=True,
                           check=True, text=True, timeout=30)
    assert [list(map(int, row.split())) for row in child.stdout.splitlines()] == expected
    return len(expected)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("run", "verify"))
    args = parser.parse_args()
    warnings.filterwarnings("ignore", category=OptimizeWarning, message="Unrecognized options detected.*")
    warnings.filterwarnings("ignore", category=RuntimeWarning, message="Unrecognized options detected.*")
    training = load(BULK / "train.json")
    truths = load(BULK / "held_and_truth.json")
    cal = load(RESULTS / "calibration.json")
    primary = load(RESULTS / "selection.json")["fit"]
    distributions = cal["probabilities_other_then_same"]
    weights = [training_weights(train["arms"]["visit"], distributions) for train in training]
    out = RESULTS / "optimization.json"
    if args.phase == "verify":
        got = load(out)
        checked = check_bounds(got["packets"], weights, truths)
        main_grade = load(RESULTS / "main.json")["graded"]
        replayed = 0
        for row, train, truth, orig, first_grade in zip(
                got["packets"], training, truths, primary, main_grade, strict=True):
            cells = row["cells"]
            selection = {**orig["selected"], "visit": {k: cells[k] for k in ("gap", "marginal")}}
            metrics = {**first_grade["metrics"], "visit": row["fitted_metrics"]}
            replayed += audit_fit(train, truth, {"status": "complete", "selected": selection},
                                  {"status": "complete", "metrics": metrics}, distributions)
            cert = cells["gap_at_f1_floor"]["cert"]
            condition = (cert is not None and cells["gap_at_f1_floor"]["within_cell_cap"]
                         and cert["upper"] < cells["gap"]["score"])
            assert condition == row["objective_only_failure"]
        save(RESULTS / "optimization_verify.json", {"utc": utc(), "checked": checked,
                                                    "replayed_held_gaps": replayed,
                                                    "column_visits": int(checked * COUNTS.sum()),
                                                    "optimization_sha256": sha(out)})
        print("integer certificates replayed", checked)
        return
    start = utc()
    catalog = Catalog()
    rows = []
    for i, (truth, weight, orig) in enumerate(zip(truths, weights, primary, strict=True)):
        selected = orig["selected"]["visit"]
        actual = truth["pools"]
        marginal_truth = len(group_edges(selected["marginal"]["groups"]) & group_edges(actual))
        floor = marginal_truth + 9
        raw_gap = cell(catalog, weight["gap"], selected["gap"]["groups"], actual, 0, 7)
        raw_freq = cell(catalog, weight["marginal"], selected["marginal"]["groups"], actual, 0, 7)
        limit = cell(catalog, weight["gap"], raw_gap["groups"], actual, floor, 9)
        eligible = limit["cert"] is not None and limit["within_cell_cap"]
        objective_only_failure = eligible and limit["cert"]["upper"] < raw_gap["score"]
        fit = {"gap": raw_gap, "marginal": raw_freq}
        graded = grade_arm(fit, truth["arms"]["visit"], truth["truth"]["visit"][5:], distributions)
        rows.append({"index": i, "cells": {**fit, "gap_at_f1_floor": limit},
                     "fitted_metrics": graded, "objective_only_failure": objective_only_failure})
        print(i, "gap", raw_gap["score"], "F1 floor", floor,
              "objective fails" if objective_only_failure else "unresolved", flush=True)
    save(out, {"utc_started": start, "utc_finished": utc(), "column_counts": COUNTS.tolist(),
               "packets": rows, "objective_only_failures": sum(r["objective_only_failure"] for r in rows)})


if __name__ == "__main__":
    main()
