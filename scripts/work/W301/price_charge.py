"""Price a fixed additional charge, then verify it on an independent menu."""
from argparse import ArgumentParser
import time
import warnings

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, OptimizeWarning, linprog, milp
from scipy.sparse import coo_array, hstack

from decision_runner import OUT, eye, groups_at, read_json, records, save, utc, witness
from followups import catalogue, member, menu_paths, packed

SCALE = 1_000_000


def columns(data, indices, detail, target):
    bag = data[indices, 1:]
    width = len(indices)
    within = bag < 83
    x = np.broadcast_to(np.arange(width)[:, np.newaxis], bag.shape)[within]
    nz = np.flatnonzero(detail[indices])
    row = np.concatenate((bag[within], np.full(width, 83), np.full(len(nz), 84)))
    col = np.concatenate((x, np.arange(width), nz))
    values = np.concatenate((np.ones(len(x) + width), detail[indices[nz]]))
    matrix = coo_array((values, (row, col)), shape=(85, width)).tocsc()
    return matrix, np.array([*([1] * 83), 27, target])


def residual(data, cost, detail, weights, demotion_price):
    padded = np.zeros(256, dtype=np.int64)
    padded[:83] = weights
    difference = cost.astype(np.int64) * SCALE - detail.astype(np.int64) * demotion_price
    for glyph in data[:, 1:].T:
        difference -= padded[glyph]
    return difference


def exact_replay(price, target, kind, arm, role=None):
    coarse = set(records(menu_paths(arm, "csv", 1)))
    fine = set(records(menu_paths("first9", "csv", 1)))
    p, q, weights = price["slot_price"], price["charge_price"], price["weights"]
    checked = 0
    min_slack = None
    for bag in records(menu_paths(arm, "csv", 2)):
        cost = bag not in coarse
        if kind == "mass":
            detail = len(bag) if cost else 0
        elif kind == "role":
            detail = int(cost and role in bag)
        else:
            detail = int(cost and bag in fine)
        delta = int(cost) * SCALE - (p + q * detail + sum(weights[a] for a in bag))
        assert delta >= 0
        min_slack = delta if min_slack is None else min(min_slack, delta)
        checked += 1
    expected = {"first5": 1_006_943, "first9": 3_398_066}[arm]
    assert checked == expected and min_slack == 0
    assert price["total"] == sum(weights) + 27 * p + target * q
    return {"columns": checked, "minimum_slack": min_slack}


def take_top(candidates, slack, limit):
    if len(candidates) <= limit:
        return candidates
    values = slack[candidates]
    cutoff = np.partition(values, limit - 1)[limit - 1]
    hard = candidates[values < cutoff]
    tied = candidates[values == cutoff][:limit - len(hard)]
    return np.concatenate((hard, tied))


def run(kind, target, cap, artificial=False, role_arm="first9"):
    started = time.process_time()
    stop = started + cap
    routes = eye()
    arm = role_arm if kind == "role" else "first5"
    budget = 8 if arm == "first9" else 10
    target_value = 1 if kind == "role" else target
    data = catalogue(arm, "physical", 2)
    indexed = packed(data)
    coarse = np.sort(packed(catalogue(arm, "physical", 1)))
    fine = np.sort(packed(catalogue("first9", "physical", 1)))
    cost = ~member(indexed, coarse)
    if kind == "mass":
        detail = cost * data[:, 0]
        rng = np.random.default_rng(301800 + target)
        chosen = (~cost).copy()
        high = read_json(OUT / "first5_mass50.json")
        chosen[high["row_ids"]] = True
    elif kind == "role":
        detail = (cost & np.any(data[:, 1:] == target, axis=1)).astype(np.uint8)
        rng = np.random.default_rng((3011000 if arm == "first9" else 3012000) + target)
        chosen = (~cost).copy()
    else:
        detail = (cost & member(indexed, fine)).astype(np.uint8)
        rng = np.random.default_rng(301700 + target)
        chosen = ~cost | (detail > 0)
    baseline = read_json(OUT / f"{arm}_main_e{budget}.json")
    chosen[baseline["row_ids"]] = True
    for size in range(1, 6):
        indices = np.flatnonzero((data[:, 0] == size) & ~chosen)
        amount = 1536 if kind == "role" else 2048
        chosen[rng.choice(indices, min(len(indices), amount), replace=False)] = True
        if kind == "role":
            compatible = np.flatnonzero((data[:, 0] == size) & (detail > 0) & ~chosen)
            chosen[rng.choice(compatible, min(len(compatible), amount), replace=False)] = True
    trace = []
    best = None
    for step in range(16 if kind == "role" else 24):
        integer_reserve = 15 if artificial else 25
        if time.process_time() >= stop - integer_reserve:
            break
        indices = np.flatnonzero(chosen)
        matrix, rhs = columns(data, indices, detail, target_value)
        objective = cost[indices].astype(float)
        if artificial:
            support = coo_array(([1.0, -1.0], ([84, 84], [0, 1])), shape=(85, 2))
            matrix = hstack([matrix, support], format="csc")
            objective = np.concatenate((objective, [20.0, 20.0]))
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=OptimizeWarning, message="Unrecognized options")
            result = linprog(objective, A_eq=matrix, b_eq=rhs, bounds=(0, None),
                             method="highs-ds", options={"time_limit": 2.0, "threads": 1})
        row = {"step": step, "working_columns": len(indices), "status": int(result.status)}
        trace.append(row)
        if not result.success:
            candidates = np.flatnonzero(~chosen)
            chosen[rng.choice(candidates, min(2048, len(candidates)), replace=False)] = True
            continue
        rounded = np.rint(result.eqlin.marginals * SCALE).astype(np.int64)
        assert np.all(np.abs(rounded) < 100_000_000)
        weights, trial_slot, demotion_price = rounded[:83], int(rounded[83]), int(rounded[84])
        slack = residual(data, cost, detail, weights, demotion_price)
        p = int(slack.min())
        total = int(weights.sum()) + 27 * p + target_value * demotion_price
        row.update(working_value=float(result.fun), certified_value=total,
                   violating_columns=int(np.count_nonzero(slack < trial_slot)))
        if best is None or total > best["total"]:
            best = {"weights": weights.tolist(), "slot_price": p, "charge_price": demotion_price,
                    "total": total, "scale": SCALE, "target": target_value}
        if total > budget * SCALE:
            break
        added = 0
        for size in range(1, 6):
            add = take_top(np.flatnonzero((data[:, 0] == size) & ~chosen & (slack < trial_slot)),
                           slack, 384)
            chosen[add] = True
            added += len(add)
        row["added"] = added
        if not added:
            break

    receipt = {"utc": utc(), "charge": kind, "target": target, "catalogue_columns": len(data),
               "charged_columns": int(np.count_nonzero(detail)), "rounds": trace,
               "certificate": best, "artificial_charge": artificial}
    if best is not None:
        receipt["independent_price_replay"] = exact_replay(
            best, target_value, kind, arm, target if kind == "role" else None)
    if best is not None and best["total"] > budget * SCALE:
        receipt["decision"] = "NO"
    else:
        receipt["decision"] = "UNKNOWN"
        indices = np.flatnonzero(chosen)
        matrix, rhs = columns(data, indices, detail, target_value)
        objective = cost[indices].astype(float)
        remain = min(20.0, stop - time.process_time() - 3)
        if remain > 0:
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore", category=RuntimeWarning,
                                        message="Unrecognized options")
                sol = milp(objective, integrality=np.ones(len(indices)),
                           bounds=Bounds(0, 1), constraints=LinearConstraint(matrix, rhs, rhs),
                           options={"time_limit": remain, "threads": 1, "mip_rel_gap": 0.0})
            receipt["restricted_integer_status"] = int(sol.status)
            if sol.x is not None:
                rows = indices[sol.x > 0.5]
                if int(cost[rows].sum()) <= budget:
                    assert len(rows) == 27 and int(detail[rows].sum()) == target_value
                    bags = [tuple(map(int, row[1:1 + row[0]])) for row in data[rows]]
                    policies = [(arm, int(arm[-1]), budget)]
                    if kind == "demotion":
                        policies.append(("first9", 9, 10 - target))
                    for arm, width, budget in policies:
                        strict = set(records(menu_paths(arm, "csv", 1)))
                        checked = witness(routes, groups_at(routes["csv"], width), bags,
                                          strict, 27, budget)
                        assert checked["exceptions"] == budget
                        receipt[f"{arm}_witness"] = checked
                    receipt["decision"] = "YES"
    receipt["cpu_seconds"] = time.process_time() - started
    suffix = "_artificial" if artificial else ""
    prefix = "first5_" if kind == "role" and role_arm == "first5" else ""
    save(f"{prefix}priced_{kind}{target}{suffix}", receipt)
    print("priced", kind, target, receipt["decision"], best and best["total"],
          len(trace), receipt["cpu_seconds"], flush=True)
    return receipt


def remaining_roles(arm):
    original = read_json(OUT / f"{arm}_local_roles.json")
    pending = set(original["original_open_exceptional_roles"])
    pending.difference_update(map(int, original["newly_witnessed_exceptional_roles"]))
    scope = sorted(pending)
    decided = {}
    bounded = {}
    total = 0.0
    cap = 560 if arm == "first9" else 140
    for a in scope:
        if a not in pending or total >= cap - 20:
            continue
        result = run("role", a, min(35, cap - total), artificial=True, role_arm=arm)
        total += result["cpu_seconds"]
        if result["decision"] == "YES":
            covered = {label for row in result[f"{arm}_witness"]["witness"] if row["lead"] == 2
                       for label in row["bag"]}
            assert a in covered
            for label in sorted(pending.intersection(covered)):
                decided[label] = a
            pending.difference_update(covered)
        if result["decision"] == "NO":
            bounded[a] = result["certificate"]["total"]
            pending.remove(a)
    save(f"{arm}_priced_roles", {"utc": utc(), "scope": scope, "witnessed": decided,
                                "excluded": bounded, "still_unknown": sorted(pending),
                                "cpu_seconds": total})


def main():
    parser = ArgumentParser()
    parser.add_argument("kind", choices=("demotion", "mass", "roles"))
    parser.add_argument("counts", type=int, nargs="*")
    parser.add_argument("--cpu", type=float, default=100)
    parser.add_argument("--artificial", action="store_true")
    parser.add_argument("--arm", choices=("first9", "first5"), default="first9")
    args = parser.parse_args()
    if args.kind == "roles":
        if args.counts:
            parser.error("roles uses the preregistered unresolved list")
        remaining_roles(args.arm)
        return
    if not args.counts:
        parser.error("provide at least one registered target")
    allowed = (1, 2) if args.kind == "demotion" else (48, 49)
    for target in args.counts:
        if target not in allowed:
            parser.error(f"{args.kind} supports {allowed}")
        if args.artificial and args.kind != "mass":
            parser.error("artificial charge is registered only for mass")
        ceiling = 45 if args.artificial else 75
        run(args.kind, target, args.cpu if args.kind == "demotion" else min(args.cpu, ceiling),
            args.artificial)


if __name__ == "__main__":
    main()
