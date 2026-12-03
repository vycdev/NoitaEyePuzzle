#!/usr/bin/env python3
"""Verify relaxed rotation mass by eliminating variables over raw offset indices."""

import json
import math
import time
from collections import defaultdict
from itertools import product

from relaxed import constraints, core_mask, holds
from screen_wraps import write_receipt
from wraps import OUT, load_inputs, maps

from flanks import free_runs

TABLE_CAP = 1_000_000


def eliminate(offset_counts, factors):
    factors = factors.copy()
    pending = set(offset_counts)
    steps = []
    while pending:
        incident = {i: [factor for factor in factors if i in factor[0]] for i in pending}
        scopes = {i: tuple(sorted({i} | {j for scope, _ in rows for j in scope}))
                  for i, rows in incident.items()}
        sizes = {i: math.prod(offset_counts[j] for j in scope) for i, scope in scopes.items()}
        variable = min(pending, key=lambda i: (sizes[i], i))
        if sizes[variable] > TABLE_CAP:
            steps.append({"variable": variable, "entries": sizes[variable], "status": "capped"})
            return None, steps
        scope = scopes[variable]
        remaining = tuple(i for i in scope if i != variable)
        coords = {i: j for j, i in enumerate(scope)}
        updates = [(tuple(coords[j] for j in inputs), table) for inputs, table in incident[variable]]
        table = defaultdict(int)
        for values in product(*(range(offset_counts[i]) for i in scope)):
            weight = 1
            for locs, factor in updates:
                weight *= factor.get(tuple(values[j] for j in locs), 0)
                if weight == 0:
                    break
            if weight:
                table[tuple(values[coords[j]] for j in remaining)] += weight
        factors = [f for f in factors if variable not in f[0]] + [(remaining, dict(table))]
        pending.remove(variable)
        steps.append({"variable": variable, "entries": sizes[variable], "status": "complete",
                      "nonzero_after_sum": len(table)})
    assert all(not scope for scope, _ in factors)
    return math.prod(table.get((), 0) for _, table in factors), steps


def tiny_control():
    # Distinct offset numbers can still represent the same projected value.
    raw = [(0, 0, 1, 2), (0, 1, 1, 2, 2), (3, 4), (5, 5, 6), (7, 7, 8)]
    factors = [((0, 1), {(i, j): 1 for i, a in enumerate(raw[0]) for j, b in enumerate(raw[1]) if a != b}),
               ((1, 2), {(i, j): 1 for i, a in enumerate(raw[1]) for j, b in enumerate(raw[2]) if a + b == 5}),
               ((3,), {(i,): 1 for i, a in enumerate(raw[3]) if a == 5})]
    actual, _ = eliminate(dict(enumerate(map(len, raw))), factors)
    brute = sum(a != b and b + c == 5 and d == 5 for a, b, c, d, _ in product(*raw))
    assert actual == brute == 72
    return brute


def factorize(bodies, runs, rules):
    offset_counts = {i: len(run["rotations"]) for i, run in enumerate(runs)}
    by_cell = {(run["name"], p): (i, p - run["lo"])
               for i, run in enumerate(runs) for p in range(run["lo"], run["hi"])}
    factors = []
    for label, a, b, chart in rules:
        scope = tuple(sorted({by_cell[cell][0] for cell in (a, b) if cell in by_cell}))
        if math.prod(offset_counts[i] for i in scope) > TABLE_CAP:
            return None, [{"factor": label, "status": "capped"}]
        factor = {}
        for values in product(*(range(offset_counts[i]) for i in scope)):
            index = dict(zip(scope, values))

            def at(cell):
                if cell not in by_cell:
                    return bodies[cell[0]][cell[1]]
                run, pos = by_cell[cell]
                return runs[run]["rotations"][index[run]][1][pos]

            if holds(at(a), at(b), chart):
                factor[values] = 1
        factors.append((scope, factor))
    return eliminate(offset_counts, factors)


def main():
    start = time.monotonic()
    fixtures = tiny_control()
    bodies, entries = load_inputs()
    charts = maps(bodies, entries)
    mask = core_mask(bodies, entries)
    runs, _ = free_runs(bodies, mask)
    actual, steps = factorize(bodies, runs, constraints(bodies, entries, charts))
    weighted = json.loads((OUT / "local_condition_pruned.json").read_text())["plan"]
    expected = weighted["conditioned_vectors"]
    if actual is not None:
        assert actual == expected and weighted["vectors"] == math.prod(len(r["rotations"]) for r in runs)
    result = {"control_legal_vectors": fixtures, "weighted_vectors": expected,
              "independent_vectors": actual, "table_cap": TABLE_CAP, "steps": steps,
              "wall_seconds": round(time.monotonic() - start, 6)}
    write_receipt("weights_audit.json", result)
    print(json.dumps({k: v for k, v in result.items() if k != "steps"}))


if __name__ == "__main__":
    main()
