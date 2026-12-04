"""Audit fractional strict capacity under independent starting phases."""
from argparse import ArgumentParser
import math
import time
import warnings

import numpy as np
from scipy.optimize import linprog, OptimizeWarning
from scipy.sparse import csc_matrix

import audit
from frontier import independent_cliques
import phase
import screen

SCALE = 1_000_000


def build_columns(levels, size_cap):
    n = len(levels)
    strict = screen.graph(levels, 1)
    groups = list(screen.cliques(strict, (1 << n) - 1, size_cap))
    rows, offsets = [], [0]
    for cls in groups:
        rows.extend((*cls, n))
        offsets.append(len(rows))
    mat = csc_matrix((np.ones(len(rows)), np.asarray(rows), np.asarray(offsets)),
                     shape=(n + 1, len(groups)))
    independent = list(independent_cliques(levels, 1, size_cap))
    assert {tuple(sorted(block)) for block in independent} == set(groups)
    return groups, mat, independent


def upper_bound(groups, mat, independent, n, slots, deadline):
    remaining = deadline - time.process_time()
    if remaining <= 0:
        return {"status": "UNKNOWN"}
    sizes = np.asarray(list(map(len, groups)))
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=OptimizeWarning, message="Unrecognized options detected.*")
        lp = linprog(-sizes, A_ub=mat, b_ub=np.asarray([1] * n + [slots]), method="highs",
                     options={"time_limit": min(4, remaining), "threads": 1})
    if not lp.success:
        return {"status": "UNKNOWN", "lp_status": int(lp.status)}
    w = [max(0, math.ceil(-SCALE * v)) for v in lp.ineqlin.marginals[:-1]]
    z = max(0, math.ceil(-SCALE * lp.ineqlin.marginals[-1]),
            max(len(cls) * SCALE - sum(w[a] for a in cls) for cls in groups))
    assert all(sum(w[a] for a in cls) + z >= len(cls) * SCALE for cls in independent)
    num = sum(w) + slots * z
    return {"status": "CHECKED", "weights": w, "class_price": z, "scale": SCALE,
            "upper_weight": num, "integer_upper": num // SCALE, "checked_columns": len(independent)}


def grade_packet(bodies, seed):
    start = time.process_time()
    deadline = start + 10
    matrices = phase.independent_directional(bodies, 83)
    assert matrices == phase.directional(bodies, 83)
    levels = phase.phase_levels(matrices)
    groups, mat, alternative = build_columns(levels, 5)
    decisions = {}
    for e in (3, 4):
        row = upper_bound(groups, mat, alternative, 83, 27 - e, deadline)
        row["strict_labels_required"] = 83 - 5 * e
        row["grade"] = "UNSAT_BOUND" if row.get("integer_upper", 83) < 83 - 5 * e else "UNKNOWN"
        decisions[str(e)] = row
    return {"seed": seed, "decisions": decisions, "cpu_seconds": time.process_time() - start}


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    start = time.process_time()
    tiny = (
        ([[0, 3, 3], [3, 0, 3], [3, 3, 0]], 1, 1),
        ([[0, 1, 1], [1, 0, 1], [1, 1, 0]], 1, 3),
        ([[0, 1, 2], [1, 0, 1], [2, 1, 0]], 2, 3),
    )
    for levels, slots, expected in tiny:
        cols, mat, alternate = build_columns(levels, 5)
        row = upper_bound(cols, mat, alternate, 3, slots, time.process_time() + 2)
        assert row["integer_upper"] == expected
    eyes = audit.csv_bodies()
    rows = []
    for seed in (None, 2133100, 2133101, 2133102):
        bodies = eyes if seed is None else audit.shuffle_again(eyes, seed, cutoff=24, bins=3)[0]
        row = grade_packet(bodies, seed)
        print(seed, {e: r.get("integer_upper") for e, r in row["decisions"].items()},
              round(row["cpu_seconds"], 3), flush=True)
        rows.append(row)
    screen.dump(screen.OUT / "phase_capacity.json",
                {"utc": args.utc, "rows": rows, "tiny_checks": len(tiny),
                 "cpu_seconds": time.process_time() - start})


if __name__ == "__main__":
    main()
