"""Price strict-bag costs for capped mixed and intervening catalogs."""
from argparse import ArgumentParser
import subprocess
import time
import warnings

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, OptimizeWarning, linprog, milp

from decision_runner import BULK, OUT, eye, groups_at, read_json, records, save, utc, witness
from followups import catalogue, member, menu_paths, packed
from price_charge import SCALE, columns, residual, take_top

SEEDS = {"merge12": 301912, "merge13": 301913, "merge23": 301923,
         "strict9_eligible5": 301995}


def verify(arm, price):
    strict = list(records(menu_paths(arm, "csv", 1)))
    path = BULK / f"{arm}_price.txt"
    path.write_text(
        f"27 {SCALE} {price['price']} {price['total']} {len(strict)}\n" +
        " ".join(map(str, price["weights"])) + "\n" +
        "".join(" ".join(map(str, [len(bag), *bag])) + "\n" for bag in strict),
        encoding="utf-8")
    result = subprocess.check_output([BULK / "verify_price", path, menu_paths(arm, "csv", 2)],
                                     text=True).split()
    columns_seen, checked, total, bound = map(int, result[:4])
    assert checked == len(strict) and total == price["total"] and bound == price["lower"]
    return {"columns": columns_seen, "strict": checked, "cpu_seconds": float(result[4])}


def key(bag):
    return int.from_bytes(bytes([len(bag), *bag, *([255] * (5 - len(bag)))]), "big")


def run(arm, maximum):
    start = time.process_time()
    limit = start + maximum
    existing = read_json(OUT / f"{arm}_interval.json")
    lower, upper = existing["optimum_interval"]
    if lower == upper:
        print(arm, "already exact", lower, flush=True)
        return
    routes = eye()
    if arm.startswith("merge"):
        strict_groups = broad_groups = existing["groups"]
    else:
        strict_groups = groups_at(routes["csv"], 9)
        broad_groups = groups_at(routes["csv"], 5)
    strict = set(records(menu_paths(arm, "physical", 1)))
    data = catalogue(arm, "physical", 2)
    keys = packed(data)
    desired = np.array(sorted(map(key, strict)), dtype=np.uint64)
    cost = ~member(keys, desired)
    detail = np.zeros(len(data), dtype=np.uint8)
    chosen = (~cost).copy()
    baseline = existing["replayed_seed_cover"]["witness"]
    positions = np.argsort(keys)
    sorted_keys = keys[positions]
    for row in baseline:
        sought = key(row["bag"])
        pos = np.searchsorted(sorted_keys, sought)
        assert sorted_keys[pos] == sought
        chosen[positions[pos]] = True
    rng = np.random.default_rng(SEEDS[arm])
    for size in range(1, 6):
        candidates = np.flatnonzero((data[:, 0] == size) & ~chosen)
        chosen[rng.choice(candidates, min(2048, len(candidates)), replace=False)] = True
    trace = []
    best = None
    for step in range(18):
        if time.process_time() >= limit - 10:
            break
        indices = np.flatnonzero(chosen)
        matrix, rhs = columns(data, indices, detail, 0)
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=OptimizeWarning, message="Unrecognized options")
            result = linprog(cost[indices].astype(float), A_eq=matrix, b_eq=rhs, bounds=(0, None),
                             method="highs-ds", options={"time_limit": 1.5, "threads": 1})
        row = {"step": step, "working_columns": len(indices), "status": int(result.status)}
        trace.append(row)
        if not result.success:
            candidates = np.flatnonzero(~chosen)
            chosen[rng.choice(candidates, min(2048, len(candidates)), replace=False)] = True
            continue
        prices = np.rint(result.eqlin.marginals[:84] * SCALE).astype(np.int64)
        weights, raw = prices[:83], int(prices[83])
        margins = residual(data, cost, detail, weights, 0)
        p = int(margins.min())
        total = int(weights.sum()) + 27 * p
        bound = (total + SCALE - 1) // SCALE
        row.update(working_value=float(result.fun), total=total, lower=bound)
        if best is None or total > best["total"]:
            best = {"weights": weights.tolist(), "price": p, "total": total, "lower": bound}
        if bound == upper:
            break
        added = 0
        for size in range(1, 6):
            add = take_top(np.flatnonzero((data[:, 0] == size) & ~chosen & (margins < raw)),
                           margins, 384)
            chosen[add] = True
            added += len(add)
        row["added"] = added
        if not added:
            break

    receipt = {"utc": utc(), "arm": arm, "seed": SEEDS[arm], "rounds": trace,
               "independently_checked_certificate": best}
    if best is not None:
        checked = verify(arm, best)
        assert checked["columns"] == len(data)
        receipt["independent_price_replay"] = checked
        lower = max(lower, best["lower"])
    remaining = min(14.0, limit - time.process_time() - 3)
    if lower < upper and remaining > 0:
        if best is not None:
            slack = residual(data, cost, detail, best["weights"], 0) - best["price"]
            admissible = (upper - 1) * SCALE - best["total"]
            chosen &= slack <= admissible
        indices = np.flatnonzero(chosen)
        matrix, rhs = columns(data, indices, detail, 0)
        objective = cost[indices].astype(float)
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=RuntimeWarning,
                                    message="Unrecognized options")
            sol = milp(objective, integrality=np.ones(len(indices)),
                       bounds=Bounds(0, 1), constraints=LinearConstraint(matrix, rhs, rhs),
                       options={"time_limit": remaining, "threads": 1, "mip_rel_gap": 0.0})
        receipt["integer_status_without_proof_credit"] = int(sol.status)
        if sol.x is not None:
            picked = indices[sol.x > 0.5]
            bags = [tuple(map(int, row[1:1 + row[0]])) for row in data[picked]]
            replay = witness(routes, broad_groups, bags,
                             set(records(menu_paths(arm, "csv", 1))), 27,
                             upper, strict_groups=strict_groups)
            upper = min(upper, replay["exceptions"])
            receipt["replay_witness"] = replay
    assert lower <= upper
    receipt["optimum_interval"] = [lower, upper]
    receipt["python_cpu"] = time.process_time() - start
    save(f"{arm}_priced", receipt)
    print(arm, [lower, upper], len(trace), receipt["python_cpu"], flush=True)


def main():
    parser = ArgumentParser()
    parser.add_argument("arms", nargs="+", choices=SEEDS)
    parser.add_argument("--cpu", default=45, type=float)
    args = parser.parse_args()
    for arm in args.arms:
        run(arm, min(args.cpu, 45))


if __name__ == "__main__":
    main()
