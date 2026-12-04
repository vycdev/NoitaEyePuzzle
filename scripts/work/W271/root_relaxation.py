"""Prove or construct an exact fractional root on integer-capped W271 splits."""

from collections import Counter
from contextlib import ExitStack
from fractions import Fraction
from itertools import combinations
from math import lcm
import time
import warnings

import numpy as np
from scipy.optimize import linprog

from decide48 import cpu, projection
from geometry import (BULK, CELL_SECONDS, LENGTHS, MENU, RESULTS, frame, independent_premises,
                      prior, read_json, same_projection, setup, write_receipt)
from membership import Premises
from replay48 import open_orbits, restore_cuts

DENOMINATORS = (64, 256, 1_024, 10_000, 65_536)


def propose(obj, matrix, bounds, seconds):
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Unrecognized options detected")
        return linprog(obj, A_ub=matrix, b_ub=bounds, bounds=(0, 1), method="highs",
                       options={"time_limit": min(40, seconds), "threads": 1})


def exact_vector(values, rows, deadline):
    for limit in DENOMINATORS:
        prior.guard(deadline)
        fractions = [Fraction(float(value)).limit_denominator(limit) for value in values]
        scale = lcm(*(value.denominator for value in fractions))
        integers = [value.numerator * (scale // value.denominator) for value in fractions]
        if (all(0 <= value <= scale for value in integers)
                and any(0 < value < scale for value in integers)
                and all(sign * sum(integers[col] for col in columns) <= rhs * scale
                        for columns, sign, rhs in rows)):
            return {"limit": limit, "scale": scale, "numerators": integers,
                    "fractional_columns": sum(0 < value < scale for value in integers),
                    "checked_inequalities": len(rows)}
    return None


def qualify(deadline):
    # Requiring each pair sum to be one forces (1/2,1/2,1/2).
    rows = [(pair, sign, sign) for pair in combinations(range(3), 2) for sign in (-1, 1)]
    matrix = np.zeros((len(rows), 3))
    for index, (columns, sign, _) in enumerate(rows):
        matrix[index, list(columns)] = sign
    reply = propose(np.ones(3), matrix, np.array([rhs for _, _, rhs in rows]),
                    prior.guard(deadline))
    result = exact_vector(reply.x, rows, deadline) if reply.status == 0 else None
    if not result or result["scale"] != 2 or result["numerators"] != [1, 1, 1]:
        raise ValueError("Exact root relaxation missed the half-integral control")
    if exact_vector(reply.x, [*rows, ((0,), 1, 0)], deadline) is not None:
        raise ValueError("Exact root validator accepted a contradictory inequality")
    return {"scale": 2, "numerators": [1, 1, 1], "mutation_rejected": True}


def cell(index, saved, times, native, literal, seconds):
    before = cpu()
    caps = MENU[index]
    labels = sorted(times)
    ticks = [times[label] for label in labels]
    deadline = time.process_time() + seconds - 0.8
    receipt = {"index": index, "ceilings": [10, *caps], "status": "UNKNOWN",
               "aggregate_followup_allowance": seconds}
    try:
        with ExitStack() as stack:
            engines = open_orbits(stack, literal, ticks, caps)
            menu = {"split": f"root_{index}"}
            model, keys, _ = projection(ticks, caps, native, stack, deadline - 3, menu)
            if not same_projection(menu, saved):
                raise ValueError("Root relaxation menu changed its geometry")
            cuts = restore_cuts(saved, labels)
            keys += list(cuts)
            model.extra.update(cuts)
            matrix, rhs = model.matrix(keys, caps)
            objective = np.array([(width / length) ** 2 for length, orbit
                                  in zip(LENGTHS, model.native, strict=True) for width in orbit.sizes])
            result = propose(objective, matrix, rhs, prior.guard(deadline) - 3)
            receipt["floating_status"] = int(result.status)
            receipt["solver_iterations"] = int(result.nit)
            if result.status == 0:
                rows = [model.coefficients(key, caps) for key in keys]
                exact = exact_vector(result.x, rows, deadline)
                if exact:
                    receipt.update(status="EXACT_FRACTIONAL_POINT", certificate=exact)
                else:
                    receipt["reason"] = "No fractional vector passed exact row replay"
            if result.status == 2:
                proof = model.proposed_cut(keys, caps, matrix, rhs, prior.guard(deadline) - 4)
                if proof is not None:
                    premise = independent_premises(times, labels, caps, engines, cuts, model, keys,
                                                   deadline - 2)
                    checked = Counter()
                    replay = Premises(times, labels, caps, engines, cuts, deadline)
                    replay.verify({"cut": proof}, {}, checked)
                    receipt.update(status="EXCLUDED_SPLIT", proof=proof, checks=dict(checked),
                                   premises=premise)
                else:
                    receipt["reason"] = "No exact replayable positive-weight contradiction"
    except TimeoutError as error:
        receipt["reason"] = str(error)
    receipt["cpu_seconds"] = cpu() - before
    if receipt["cpu_seconds"] > seconds:
        receipt["status"] = "UNKNOWN"
        receipt["reason"] = "Root diagnostic exceeded its allocation CPU ceiling"
    return receipt


def main():
    before, wall = cpu(), time.monotonic()
    native, literal, _, _, _, _ = setup(BULK / "root_check")
    controls = qualify(time.process_time() + 8)
    times, _, _, digest = frame()
    prior_marginal = read_json(RESULTS / "marginal_frontier.json")
    primary = read_json(RESULTS / "frontier.json")
    batch = read_json(RESULTS / "batched_census.json")
    spent = {row["index"]: row["projection_cpu_seconds_through_marginal"] for row in prior_marginal["tested"]}
    report = {"controls": controls, "frame_sha256": digest, "tested": []}
    for split in primary["tested"]:
        index = split["index"]
        if split["status"] != "UNKNOWN":
            continue
        saved = read_json(RESULTS / f"split_{index}.json")
        if saved["candidates"] or "initial_selector" in saved:
            continue
        charge = (saved["cpu_seconds"] + spent[index] + batch["shared_charge_per_allocation"]
                  - saved.get("projection_cpu_seconds", saved["cpu_seconds"]))
        remaining = min(75, CELL_SECONDS - charge)
        if remaining <= 5:
            cell_report = {"index": index, "status": "UNKNOWN",
                           "reason": "Insufficient aggregate allocation time"}
        else:
            cell_report = cell(index, saved, times, native, literal, remaining)
        report["tested"].append(cell_report)
        print(f"{[10, *MENU[index]]}: {cell_report['status']}", flush=True)
        write_receipt("root_relaxation", report)
    report.update(cpu_seconds=cpu() - before, wall_seconds=time.monotonic() - wall,
                  utc=prior.placement.stamp())
    write_receipt("root_relaxation", report)


if __name__ == "__main__":
    main()
