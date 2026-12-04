"""Separate omitted class inequalities in the fractional strict-coverage dual."""
from argparse import ArgumentParser
import math
import time
import warnings

import numpy as np
from scipy.optimize import linprog, OptimizeWarning

import audit
import phase
from phase_capacity import build_columns, SCALE
import screen


def solve(groups, matrix, independent, n, slots, deadline):
    active = {i for i, block in enumerate(groups) if len(block) <= 2}
    sizes = np.asarray(list(map(len, groups)))
    constraints = matrix.transpose().tocsr()
    goal = np.asarray([1] * n + [slots])
    best = None
    iterations = 0
    for _ in range(24):
        remaining = deadline - time.process_time()
        if remaining <= 0:
            break
        ids = np.asarray(sorted(active), dtype=np.intp)
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=OptimizeWarning, message="Unrecognized options detected.*")
            lp = linprog(goal, A_ub=-constraints[ids], b_ub=-sizes[ids], method="highs",
                         options={"time_limit": min(remaining, 1.5), "threads": 1})
        if not lp.success:
            break
        weights = [max(0, math.ceil(x * SCALE)) for x in lp.x[:-1]]
        follower = np.asarray(weights + [0], dtype=np.int64)
        required = sizes * SCALE - constraints @ follower
        z = max(0, math.ceil(lp.x[-1] * SCALE), int(required.max()))
        weight = sum(weights) + slots * z
        if best is None or weight < best["scaled_upper"]:
            best = {"weights": weights, "class_price": z, "scale": SCALE,
                    "integer_upper": weight // SCALE, "scaled_upper": weight}
        iterations += 1
        violations = sizes - constraints @ lp.x
        violations[ids] = -np.inf
        omitted = np.flatnonzero(violations > 1e-8)
        if not len(omitted):
            break
        if len(omitted) > 128:
            omitted = omitted[np.argpartition(violations[omitted], -128)[-128:]]
        active.update(omitted.tolist())
    if best is None:
        return {"status": "UNKNOWN", "iterations": iterations}
    assert all(sum(best["weights"][a] for a in block) + best["class_price"] >= len(block) * SCALE
               for block in independent)
    best.update(status="CHECKED", iterations=iterations, checked_columns=len(independent))
    return best


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    start = time.process_time()
    for difference, expected in ((1, 3), (2, 1), (3, 1)):
        levels = [[difference if a != b else 0 for b in range(3)] for a in range(3)]
        groups, matrix, indep = build_columns(levels, 5)
        verified = solve(groups, matrix, indep, 3, 1, time.process_time() + 2)
        assert verified["integer_upper"] == expected
    eyes = audit.csv_bodies()
    rows = []
    for seed in (None, 2133100, 2133101, 2133102):
        packet_start = time.process_time()
        bodies = eyes if seed is None else audit.shuffle_again(eyes, seed, cutoff=24, bins=3)[0]
        directions = phase.independent_directional(bodies, 83)
        assert directions == phase.directional(bodies, 83)
        levels = phase.phase_levels(directions)
        groups, matrix, indep = build_columns(levels, 5)
        decisions = {}
        for e in (3, 4):
            cap = min(packet_start + 8, time.process_time() + 3.5)
            row = solve(groups, matrix, indep, 83, 27 - e, cap)
            row["required"] = 83 - 5 * e
            row["grade"] = "UNSAT_BOUND" if row.get("integer_upper", 83) < row["required"] else "UNKNOWN"
            decisions[str(e)] = row
        rows.append({"seed": seed, "decisions": decisions,
                     "cpu_seconds": time.process_time() - packet_start})
        print(seed, {k: v.get("integer_upper") for k, v in decisions.items()}, flush=True)
    screen.dump(screen.OUT / "phase_capacity_dual.json",
                {"utc": args.utc, "rows": rows, "tiny_checks": 3,
                 "cpu_seconds": time.process_time() - start})


if __name__ == "__main__":
    main()
