"""Bracket exact synthetic short-complete-word exposures in fixed orders."""

import json
from random import Random
import time

from complete_boundary import solve
from core import RESULTS
from joint import affine_actions, optimize
from plants import Q, SEED
from run import write


def first_rejection(pairs, cap, affines):
    for d in range(len(pairs) + 1):
        rank, _ = optimize(Q, pairs[:d], affines)
        if rank is None or rank > cap:
            return d
    raise AssertionError("the rank-41 control should be rejected at full exposure")


def bracket(pairs, length, upper, affines, prior_sat=0):
    assert prior_sat < upper
    started = time.monotonic()
    cap = 2 * length
    statuses = []
    lo, hi = prior_sat, upper
    for d in range(upper - 1, max(prior_sat, upper - 5), -1):
        result = solve(Q, pairs[:d], cap, affines)
        statuses.append({"exposure": d, **result})
        if result["status"] == "SAT":
            lo = max(lo, d)
            break
        if result["status"] == "UNSAT":
            hi = min(hi, d)
    return {"length": length, "combined_rejection": upper, "exact_first_rejection": hi if hi == lo + 1 else None,
            "last_proved_sat_exposure": lo, "first_proved_unsat_exposure": hi,
            "checks": statuses, "seconds": time.monotonic() - started}


def main():
    started = time.monotonic()
    affines = tuple(affine_actions(Q))
    joint = json.loads((RESULTS / "joint.json").read_text())
    exposure = json.loads((RESULTS / "exposure.json").read_text())
    plants = json.loads((RESULTS / "plants.json").read_text())
    high = next(row for row in plants["packets"] if row["id"] == "rank41_complete")["permutation"]
    fixed_orders = {}
    for name, witness in exposure["witnesses"].items():
        pairs = witness["arrows"]
        past_sat = 2
        fixed_orders[name] = []
        for length in range(4, 20):
            upper = joint["f83"]["exposure"][name]["thresholds"][length]["combined_first_rejection"]
            result = bracket(pairs, length, upper, affines, past_sat)
            fixed_orders[name].append(result)
            past_sat = result["last_proved_sat_exposure"]
    rng = Random(SEED + 6)
    shuffled = []
    for i in range(4):
        domain = list(range(Q))
        rng.shuffle(domain)
        pairs = [(x, high[x]) for x in domain]
        upper = first_rejection(pairs, 40, affines)
        shuffled.append({"index": i, "input_order": domain,
                         **bracket(pairs, 20, upper, affines, 2)})
    write("frontier.json", {"fixed_orders": fixed_orders, "shuffled": shuffled,
                             "seconds": time.monotonic() - started})


if __name__ == "__main__":
    main()
