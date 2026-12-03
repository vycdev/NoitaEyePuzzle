"""Verify alphabet-only feasibility via determinants, without recovering charts."""

import json
import random
import time
from itertools import permutations
from pathlib import Path

import atlas_followup as diagnostic
import chart_bound
import profile_bound
import trial


SEED = 20261203104
CONTROL_SEED = 20261203105
PRIMES = (1_000_000_007, 1_000_000_009)


def exact_determinant(matrix):
    a = [list(row) for row in matrix]
    sign = divisor = 1
    for k in range(len(a) - 1):
        pivot_at = next((i for i in range(k, len(a)) if a[i][k]), None)
        if pivot_at is None:
            return 0
        if pivot_at != k:
            a[k], a[pivot_at] = a[pivot_at], a[k]
            sign *= -1
        pivot = a[k][k]
        for i in range(k + 1, len(a)):
            lead = a[i][k]
            for j in range(k + 1, len(a)):
                a[i][j], remainder = divmod(pivot * a[i][j] - lead * a[k][j], divisor)
                assert remainder == 0
            a[i][k] = 0
        divisor = pivot
    return sign * a[-1][-1]


def modular_determinant(matrix, prime):
    a = [list(row) for row in matrix]
    det = 1
    for i, row in enumerate(a):
        pivot_at = next((j for j in range(i, len(a)) if row[j]), None)
        if pivot_at is None:
            return 0
        if pivot_at != i:
            for work in a:
                work[i], work[pivot_at] = work[pivot_at], work[i]
            det = -det
        lead = row[i]
        det = det * lead % prime
        inverse = pow(lead, -1, prime)
        for j in range(i + 1, len(a)):
            rhs = a[j]
            if rhs[i]:
                factor = rhs[i] * inverse % prime
                for k in range(i, len(a)):
                    rhs[k] = (rhs[k] - factor * row[k]) % prime
    return det


def determinants(allowed, rng):
    draws = []
    for _ in range(4):
        weights = tuple(tuple(rng.randint(1, 97) if legal else 0 for legal in row) for row in allowed)
        det = exact_determinant(weights)
        residues = [modular_determinant(weights, prime) for prime in PRIMES]
        assert residues == [det % prime for prime in PRIMES]
        draws.append({"integer": str(det), "remainders": residues})
    return draws


def calibrate():
    rng = random.Random(CONTROL_SEED)
    planted_nonzero = 0
    for case in range(128):
        n = 6
        allowed = [[rng.randrange(3) == 0 for _ in range(n)] for _ in range(n)]
        if case < 64:
            assignment = rng.sample(range(n), n)
            for glyph, rank in enumerate(assignment):
                allowed[glyph][rank] = True
        else:
            empty = rng.randrange(n)
            for row in allowed:
                row[empty] = False
        exists = any(all(allowed[i][rank] for i, rank in enumerate(chart)) for chart in permutations(range(n)))
        assert exists == (case < 64)
        draws = determinants(allowed, rng)
        assert any(int(draw["integer"]) for draw in draws) == exists
        planted_nonzero += exists
    return {"possible_with_nonzero_determinant": planted_nonzero, "impossible_with_zero_determinants": 128 - planted_nonzero}


def main():
    start = trial.utc_now()
    tic = time.perf_counter()
    protocol = trial.NOTE.read_text().split("### Follow-up 7", 1)[1].split("## Limits", 1)[0].split(
        "#### Follow-up 7 results", 1
    )[0]
    controls = calibrate()
    receipt = json.loads((trial.RESULT / "chart_bound.json").read_text())
    survivors = [setting for setting in diagnostic.MASK_MENU
                 if receipt["findings"][diagnostic.setting_label(setting)]["lower_bound"] == 0]
    assert len(survivors) == 6 and not any(
        row["lower_bound"] == 0 for setting, row in receipt["findings"].items() if setting.endswith("/late")
    )
    bodies, physical, _, _ = diagnostic.inputs()
    length = max(map(len, bodies))
    table = profile_bound.translation_table(chart_bound.PROFILE)
    rng = random.Random(SEED)
    audit = {}
    for setting in survivors:
        closed, stepped = chart_bound.clocks(setting, length)
        costs = chart_bound.costs(bodies, closed, table)
        assert costs == chart_bound.physical_costs(physical, stepped)
        allowed = tuple(tuple(cell == 0 for cell in row) for row in costs)
        draws = determinants(allowed, rng)
        audit[diagnostic.setting_label(setting)] = {
            "allowed_cells": sum(map(sum, allowed)),
            "determinants": draws,
            "compatibility_certified": any(int(draw["integer"]) != 0 for draw in draws),
        }
    record = {
        "started_utc": start,
        "finished_utc": trial.utc_now(),
        "elapsed_seconds": time.perf_counter() - tic,
        "protocol_sha256": trial.digest(protocol.encode()),
        "script_sha256": trial.digest(Path(__file__).read_bytes()),
        "seed": SEED,
        "control_seed": CONTROL_SEED,
        "calibration": controls,
        "modular_primes": PRIMES,
        "eye": audit,
    }
    trial.dump(trial.RESULT / "compatibility.json", record)
    print(json.dumps({setting: {
        "allowed_cells": row["allowed_cells"],
        "nonzero_determinants": sum(int(draw["integer"]) != 0 for draw in row["determinants"]),
    } for setting, row in audit.items()}, indent=2))


if __name__ == "__main__":
    main()
