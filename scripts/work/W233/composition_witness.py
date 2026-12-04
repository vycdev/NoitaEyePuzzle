"""Confirm critical support witnesses with a direct original-column oracle."""

from itertools import product
from time import monotonic

from w233 import IDS, RESULTS, Budget, eye_menu, read, save, validate_chart

P = 83


def basis(rows, variables):
    matrix = [row.copy() for row in rows]
    pivot_at = {}
    rank = 0
    for col in range(variables):
        pivot = next((i for i in range(rank, len(matrix)) if matrix[i][col]), None)
        if pivot is None:
            continue
        lead = matrix[pivot]
        factor = pow(lead[col], -1, P)
        lead = [n * factor % P for n in lead]
        matrix[pivot], matrix[rank] = matrix[rank], lead
        for i, row in enumerate(matrix):
            if i != rank and row[col]:
                scale = row[col]
                matrix[i] = [(x - scale * y) % P for x, y in zip(row, lead)]
        pivot_at[col] = rank
        rank += 1
    if any(row[-1] for row in matrix[rank:]):
        return None, None
    return matrix, pivot_at


def composed(witness):
    a, b = witness["params"][8]
    c, d = witness["params"][14]
    h, k = witness["params"][10]
    return (h, k) == (a * c % P, (c * b + d) % P)


def witness_at(types, slopes, require_intercepts, budget):
    labels = sorted({glyph for _, x, y in types for glyph in (x, y)})
    glyph_index = {x: j for j, x in enumerate(labels)}
    n = len(labels)
    width = n + 4
    equations = []
    for i, x, y in types:
        m = IDS.index(i)
        row = [0] * (width + 1)
        row[glyph_index[y]] = 1
        row[glyph_index[x]] = (row[glyph_index[x]] - slopes[m]) % P
        row[n + m] = P - 1
        equations.append(row)
    if require_intercepts:
        row = [0] * (width + 1)
        row[n:n + 4] = [(-slopes[2]) % P, 1, P - 1, 0]
        equations.append(row)
    for x, value in ((0, 0), (1, 1)):
        row = [0] * (width + 1)
        row[x] = 1
        row[-1] = value
        equations.append(row)
    matrix, pivots = basis(equations, width)
    if matrix is None:
        return {"verdict": "inconsistent", "dimension": None}
    parameters = sorted(set(range(width)) - pivots.keys())
    stats = {"dimension": len(parameters), "tested_assignments": 0}
    forms = []
    for x in range(n):
        if x in pivots:
            row = matrix[pivots[x]]
            forms.append((row[-1], *(-row[j] % P for j in parameters)))
        else:
            forms.append((0, *(int(j == x) for j in parameters)))
    if len(set(forms)) < len(forms):
        return {**stats, "verdict": "collision"}
    if P ** len(parameters) > 6889:
        return {**stats, "verdict": "unknown"}
    for candidate in product(range(P), repeat=len(parameters)):
        budget.check()
        stats["tested_assignments"] += 1
        solutions = [0] * width
        for j, x in zip(parameters, candidate):
            solutions[j] = x
        for col, k in pivots.items():
            row = matrix[k]
            solutions[col] = (row[-1] - sum(row[j] * x for j, x in zip(parameters, candidate))) % P
        if len(set(solutions[:n])) != n:
            continue
        seen = dict(zip(labels, solutions[:n]))
        unused = iter(sorted(set(range(P)) - set(seen.values())))
        chart = [seen[x] if x in seen else next(unused) for x in range(P)]
        witness = {"chart": chart, "params": dict(zip(IDS, zip(slopes, solutions[n:])))}
        assert not require_intercepts or composed(witness)
        return {**stats, "verdict": "witness", "witness": witness}
    return {**stats, "verdict": "exhausted"}


def main():
    budget = Budget(30)
    then = monotonic()
    packet, _, _, _, _, _, meta = eye_menu()
    core = read(RESULTS / "conditional_core.json")
    old = read(RESULTS / "critical_witnesses.json")
    support = set(core["verified"]["rows"])
    records = []
    support_universe = set(range(len(packet.types)))
    for row in old["checks"]:
        if "witness" not in row:
            continue
        source = row["witness"]
        witness = {"chart": source["chart"], "params": {int(k): v for k, v in source["params"].items()}}
        assert row["type"] in support and composed(witness)
        retained = support - {row["type"], row["also_removed"]}
        validated = validate_chart(packet, support_universe - retained, witness)
        records.append({"type": row["type"], "inherited": True, "full_composition": True,
                        "retained_cells": validated["positions"]})
    for row in core["tested"]:
        if row["status"] != "X":
            continue
        shrink = row["candidate_cut"]
        ordinal, extra, _ = row["receipt"]
        retained = support - {shrink, extra}
        types = [packet.types[j] for j in sorted(retained)]
        attempts = [witness_at(types, row["slopes"], with_shifts, budget) for with_shifts in (False, True)]
        for attempt in attempts:
            if "witness" in attempt:
                attempt["physical_replay"] = validate_chart(packet, support_universe - retained,
                                                           attempt["witness"])
        records.append({"type": shrink, "extra_cut": extra, "ordinal": ordinal, "slopes": row["slopes"],
                        "slope_test": attempts[0], "full_test": attempts[1],
                        "full_composition": attempts[1]["verdict"] == "witness"})
    assert {row["type"] for row in records} == support and len(records) == len(support)
    result = {"input": meta, "checked_support": sorted(support), "checks": records,
              "verified_minimality": all(row["full_composition"] for row in records),
              "cpu_seconds": budget.used, "wall_seconds": monotonic() - then}
    save("composition_witnesses", result)
    print("full composition witnesses", sum(row["full_composition"] for row in records), "of", len(support),
          "CPU", round(budget.used, 3))


if __name__ == "__main__":
    main()
