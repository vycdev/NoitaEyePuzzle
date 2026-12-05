"""Replayed upper and weighted incidence lower bounds on uniform row repair."""

import argparse
from collections import Counter
from itertools import product
import json
import math
import os
import random
import resource
import time
import warnings

# HiGHS and BLAS must stay in the one allocated CPU lane.
for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

from screen import (ANCHOR, RESULTS, SIZE, all_permutations, eyes, group,
                    incidences, oracle_masks, save, utc)
from stationary import complete_maps, labels, popcount, replay_maps

TINY_SEED = 2026120432205
START_SEED = 2026120432206
CAP = 180
DENOMINATOR = 1_000_000


def weighted_arrows(rows):
    return [(r, x, y, weight) for r, row in enumerate(rows)
            for (x, y), weight in sorted(Counter(tuple(sorted((a, b)))
                                                 for _, a, b in row if a != b).items())]


def matrix(constraints, columns):
    i, j, v = [], [], []
    for row_id, row in enumerate(constraints):
        for index, value in row:
            i.append(row_id)
            j.append(index)
            v.append(value)
    return coo_matrix((v, (i, j)), shape=(len(constraints), columns)).tocsc()


def optimize_upper(rows, size, need, anchor, cap, seconds):
    moving = weighted_arrows(rows)
    t = size + len(moving)
    cols = t + 1
    constraints = []
    lower, upper = [], []

    def add(entries, lo, hi):
        constraints.append(entries)
        lower.append(lo)
        upper.append(hi)

    add([(x, 1) for x in range(size)], need, need)
    if anchor is not None:
        add([(anchor, 1)], 1, 1)
    per_row = [[] for _ in rows]
    for i, (r, x, y, count) in enumerate(moving, size):
        add([(x, 1), (i, -1)], -np.inf, 0)
        add([(y, 1), (i, -1)], -np.inf, 0)
        per_row[r].append((i, count))
    for terms in per_row:
        add(terms + [(t, -1)], -np.inf, 0)
    objective = np.zeros(cols)
    objective[t] = 1
    integer = np.zeros(cols)
    integer[:size] = 1
    integer[t] = 1
    hi = np.ones(cols)
    hi[t] = cap
    options = {"time_limit": seconds, "mip_rel_gap": 0.0, "threads": 1}
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Unrecognized options detected")
        result = milp(objective, integrality=integer,
                      constraints=LinearConstraint(matrix(constraints, cols), lower, upper),
                      bounds=Bounds(np.zeros(cols), hi), options=options)
    pool = None
    if result.x is not None:
        pool = {x for x in range(size) if result.x[x] > .5}
        assert len(pool) == need and (anchor is None or anchor in pool)
    return pool, {"status": int(result.status), "message": str(result.message),
                  "reported_objective": result.fun, "reported_dual_bound": result.get("mip_dual_bound"),
                  "nodes": result.get("mip_node_count")}


def row_costs(rows, pool):
    return [sum(x != y and (x in pool or y in pool) for _, x, y in row) for row in rows]


def costs_key(costs):
    return tuple(sorted(costs, reverse=True))


class GreedySearch:
    def __init__(self, rows, size):
        self.size = size
        self.nrow = len(rows)
        self.bits = [[0] * self.nrow for _ in range(size)]
        for r, row in enumerate(rows):
            for i, (_, x, y) in enumerate(row):
                if x != y:
                    self.bits[x][r] |= 1 << i
                    self.bits[y][r] |= 1 << i

    def covered(self, pool):
        out = [0] * self.nrow
        for label in pool:
            for r, cells in enumerate(self.bits[label]):
                out[r] |= cells
        return out

    def add_key(self, active, label):
        return costs_key([popcount(a | b) for a, b in zip(active, self.bits[label])])

    def search(self, need, anchor, seed, starts):
        rng = random.Random(seed)
        labels_ = set(range(self.size))
        best, best_key = None, None
        for trial in range(starts):
            fixed = set() if anchor is None else {anchor}
            prefix = min(need - len(fixed), trial % 6)
            fixed.update(rng.sample(sorted(labels_ - fixed), prefix))
            while len(fixed) < need:
                active = self.covered(fixed)
                order = sorted(labels_ - fixed)
                rng.shuffle(order)
                best_add = min(order, key=lambda x: self.add_key(active, x))
                fixed.add(best_add)
            key = costs_key([popcount(m) for m in self.covered(fixed)])
            for _ in range(24):
                improved = None
                for out in sorted(fixed - {anchor}):
                    active = self.covered(fixed - {out})
                    for into in sorted(labels_ - fixed):
                        score = self.add_key(active, into)
                        if score < key:
                            key = score
                            improved = out, into
                if improved is None:
                    break
                out, into = improved
                fixed.remove(out)
                fixed.add(into)
            if best_key is None or key < best_key:
                best, best_key = fixed, key
        return best


def charge_certificate(rows, size, need, anchor, *, included=(), omitted=(), advise=False):
    selected = set(included) | ({anchor} if anchor is not None else set())
    rejected = set(omitted)
    eligible = set(range(size)) - selected - rejected
    assert not selected & rejected and 0 <= need - len(selected) <= len(eligible)
    n = len(rows)
    edges = weighted_arrows(rows)
    forced = [0] * n
    residual = []
    for r, x, y, multiplicity in edges:
        if x in selected or y in selected:
            forced[r] += multiplicity
        elif x in eligible or y in eligible:
            residual.append((r, x, y, multiplicity))
    a = n + 2 * len(residual)
    columns = a + 1 + size
    objective = np.zeros(columns)
    objective[:n] = -np.asarray(forced)
    objective[a] = -(need - len(selected))
    objective[a + 1:] = 1
    towards = [[] for _ in range(size)]
    constraints = []
    for k, (r, x, y, multiplicity) in enumerate(residual):
        first, second = n + 2 * k, n + 2 * k + 1
        constraints.append([(r, -multiplicity), (first, 1), (second, 1)])
        towards[x].append((first, -1))
        towards[y].append((second, -1))
    pivot_row = {}
    for x in sorted(eligible):
        pivot_row[x] = len(constraints)
        constraints.append([(a, 1), (a + 1 + x, -1), *towards[x]])
    equality = matrix([[(i, 1) for i in range(n)]], columns)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Unrecognized options detected")
        result = linprog(objective, A_ub=matrix(constraints, columns),
                         b_ub=np.zeros(len(constraints)), A_eq=equality, b_eq=[1],
                         bounds=(0, None), method="highs", options={"threads": 1})
    assert result.success, result.message

    weights = [max(0, round(w * DENOMINATOR)) for w in result.x[:n]]
    allocations = []
    for k, (r, x, y, count) in enumerate(residual):
        allowance = weights[r] * count
        p = min(allowance, max(0, math.floor(result.x[n + 2 * k] * DENOMINATOR))) if x in eligible else 0
        q = min(allowance - p, max(0, math.floor(result.x[n + 2 * k + 1] * DENOMINATOR))) if y in eligible else 0
        if p or q:
            allocations.append([r, x, y, p, q])
    certificate = {"row_weights": weights, "allocations": allocations,
                   "continuous_lp_objective": -float(result.fun)}
    if not advise:
        return certificate
    primal = {x: max(0, min(1, -float(result.ineqlin.marginals[i])))
              for x, i in pivot_row.items()}
    return certificate, primal


def replay_certificate(physical_rows, size, need, anchor, certificate):
    weights = certificate["row_weights"]
    assert len(weights) == len(physical_rows)
    assert all(isinstance(w, int) and w >= 0 for w in weights) and sum(weights) > 0
    limits = Counter()
    committed = 0
    for r, row in enumerate(physical_rows):
        for _, u, v in row:
            if u == v:
                continue
            if anchor == u or anchor == v:
                committed += weights[r]
            else:
                x, y = sorted((u, v))
                limits[r, x, y] += weights[r]
    charges = [0] * size
    seen = set()
    for r, x, y, px, py in certificate["allocations"]:
        key = (r, x, y)
        assert key not in seen and key in limits
        assert isinstance(px, int) and isinstance(py, int) and min(px, py) >= 0
        assert px + py <= limits[key]
        charges[x] += px
        charges[y] += py
        seen.add(key)
    absent = [charges[x] for x in range(size) if x != anchor]
    k = need - (anchor is not None)
    numerator, denominator = committed + sum(sorted(absent)[:k]), sum(weights)
    lower = (numerator + denominator - 1) // denominator
    return {"numerator": numerator, "denominator": denominator, "lower": lower,
            "forced_anchor_charge": committed, "label_charges": charges}


def oracle(rows, size, need, anchor, perms):
    max_budget = max(map(len, rows))
    for budget in range(max_budget + 1):
        possible = [oracle_masks(row, perms, budget) for row in rows]
        for pool in range(1 << size):
            if popcount(pool) != need or (anchor is not None and not pool & (1 << anchor)):
                continue
            if all(any(pool & m == pool for m in row) for row in possible):
                return budget
    raise AssertionError("deleting every cell must be legal")


def check_tool(rows, physical_rows, size, need, anchor, seed, starts, seconds):
    heuristic = GreedySearch(rows, size).search(need, anchor, seed, starts)
    hint_costs = row_costs(physical_rows, heuristic)
    from_solver, numeric = optimize_upper(rows, size, need, anchor, max(hint_costs), seconds)
    candidate = heuristic
    if from_solver is not None and costs_key(row_costs(physical_rows, from_solver)) < costs_key(hint_costs):
        candidate = from_solver
    costs = row_costs(physical_rows, candidate)
    upper = max(costs)
    certificate = charge_certificate(rows, size, need, anchor)
    rational = replay_certificate(physical_rows, size, need, anchor, certificate)
    assert rational["lower"] <= upper
    assert len(candidate) == need and (anchor is None or anchor in candidate)
    reservoir = sum(1 << x for x in candidate)
    maps, offsets = complete_maps(rows, size, reservoir, costs)
    replay_maps(physical_rows, size, reservoir, [upper] * len(rows), maps, offsets)
    assert list(map(len, offsets)) == costs
    return {"lp_certificate": certificate, "rational_replay": rational,
            "numeric": numeric, "heuristic_upper": max(hint_costs),
            "upper": upper, "pool": sorted(candidate), "row_costs": costs,
            "permutations": maps, "removed_offsets": offsets}


def qualify():
    rng = random.Random(TINY_SEED)
    by_size = {size: all_permutations(size) for size in range(2, 8)}
    counts = {"packets": 96, "grades": 0, "charge_exact": 0}
    for i in range(96):
        size = 2 + i % 6
        need = rng.randint(1, size)
        rows = []
        for _ in range(1 + i % 5):
            n = rng.randrange(size + 1)
            permutations_ = zip(rng.sample(range(size), n), rng.sample(range(size), n))
            rows.append(incidences(arrow for arrow in permutations_
                                   for _ in range(rng.randint(1, 3))))
        for anchor in (None, 0):
            truth = oracle(rows, size, need, anchor, by_size[size])
            checked = check_tool(rows, rows, size, need, anchor, START_SEED + i, 3, 5)
            assert checked["numeric"]["status"] == 0
            assert round(checked["numeric"]["reported_objective"]) == checked["upper"] == truth
            assert checked["rational_replay"]["lower"] <= truth
            counts["grades"] += 1
            counts["charge_exact"] += checked["rational_replay"]["lower"] == truth
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("qualify", "eye"))
    parser.add_argument("--trim", type=int, choices=(0, 4))
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (CAP, CAP + 1))
    start, started = time.process_time(), utc()
    if args.phase == "qualify":
        out = {"start_utc": started, "counts": qualify(), "end_utc": utc(),
               "cpu_s": time.process_time() - start, "tiny_seed": TINY_SEED}
        save("minimax_qualification.json", out)
        print(out, flush=True)
        return
    assert args.trim is not None
    assert json.loads((RESULTS / "minimax_qualification.json").read_text())["counts"]["grades"] == 192
    passages, arrows, physical, _ = eyes()
    rows = group(passages, arrows, args.trim)
    physical_rows = group(passages, physical, args.trim)
    cases = {}
    out = {"start_utc": started, "trim_per_end": args.trim, "cases": cases,
           "start_seed": START_SEED + args.trim, "status": "RUNNING"}
    for index, (anchor, need) in enumerate(product((None, ANCHOR), (27, 30))):
        name = f"{'anchor' if anchor is not None else 'free'}_{need}"
        cases[name] = check_tool(rows, physical_rows, SIZE, need, anchor,
                                 START_SEED + args.trim, 12, 28)
        lower = cases[name]["rational_replay"]["lower"]
        upper = cases[name]["upper"]
        print(name, lower, upper, cases[name]["numeric"], flush=True)
        if time.process_time() - start >= CAP - 33 and index < 3:
            break
    out["status"] = "COMPLETE" if len(cases) == 4 else "UNKNOWN"
    out["end_utc"] = utc()
    out["cpu_s"] = time.process_time() - start
    save(f"minimax_trim{args.trim}.json", out)


if __name__ == "__main__":
    main()
