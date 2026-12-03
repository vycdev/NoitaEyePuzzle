"""Joint membership projection with independently verified feasibility certificates."""

from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
import resource
import time
import warnings

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_array, vstack

import screen
from subsets import paired_orbits

CAP_CPU = 450
CELL_CPU = 60
MAX_ROUNDS = 64
EYE_LENGTHS = (35, 37)
EYE_MENU = ((15, 15), (15, 16), (16, 15), (15, 17), (16, 16), (17, 15))
SEED = 15720261206


class Membership:
    def __init__(self, times, lengths):
        self.times = times
        self.lengths = lengths
        self.n = len(times)
        self.orbits = [paired_orbits(times, length) for length in lengths]
        self.residues = [
            [sorted(x for x, ticks in enumerate(times) if r in {t % length for t in ticks})
             for r in range(length)]
            for length in lengths
        ]

    def columns(self, group, labels):
        return tuple(self.n * group + x for x in labels)

    def coefficients(self, key, budgets, audit=False):
        kind, group, *ids = key
        if kind == "disjoint":
            first, = ids
            return (first, first + self.n), 1, 1
        if kind == "box":
            col, sign = ids
            return (col,), sign, int(sign == 1)
        if kind == "size":
            sign, = ids
            return self.columns(group, range(self.n)), sign, sign * self.lengths[group]
        if kind == "single":
            x, = ids
            if audit and len(self.orbits[group][1].sets[x]) <= budgets[group]:
                raise ValueError("Invalid singleton certificate row")
            return self.columns(group, ids), 1, 0
        if kind == "residue":
            r, = ids
            if audit:
                literal = self.orbits[group][1]
                labels = [x for x, residues in enumerate(literal.sets) if r in residues]
            else:
                labels = self.residues[group][r]
            return self.columns(group, labels), 1, budgets[group]
        if kind == "pair":
            if audit and self.orbits[group][1].pair_min[tuple(ids)] <= budgets[group]:
                raise ValueError("Invalid pair certificate row")
            return self.columns(group, ids), 1, 1
        if kind == "triple":
            if audit and self.orbits[group][1].triple_fits(ids, budgets[group]):
                raise ValueError("Invalid triple certificate row")
            return self.columns(group, ids), 1, 2
        raise ValueError("Unknown projection row")

    def initial_rows(self, budgets):
        n = self.n
        rows = [("disjoint", 0, x) for x in range(n)]
        rows.extend(("box", 0, x, sign) for x in range(2 * n) for sign in (-1, 1))
        for group, (length, ceiling, (orbit, _)) in enumerate(zip(self.lengths, budgets, self.orbits)):
            rows.extend([("size", group, -1), ("size", group, 1)])
            rows.extend(("single", group, x) for x, size in enumerate(orbit.sizes) if size > ceiling)
            rows.extend(("residue", group, r) for r in range(length) if len(self.residues[group][r]) > ceiling)
            rows.extend(
                ("pair", group, x, y) for (x, y), size in orbit.pair_min.items()
                if size > ceiling and max(orbit.sizes[x], orbit.sizes[y]) <= ceiling
            )
        return rows

    def matrix(self, keys, budgets):
        index, columns, entries, bounds = [], [], [], []
        for i, key in enumerate(keys):
            row, value, bound = self.coefficients(key, budgets)
            index.extend([i] * len(row))
            columns.extend(row)
            entries.extend([value] * len(row))
            bounds.append(bound)
        arrays = tuple(np.asarray(values, dtype=np.int64) for values in (index, columns, entries))
        matrix = coo_array((arrays[2], arrays[:2]), shape=(len(keys), 2 * self.n)).tocsc()
        return matrix, np.asarray(bounds)

    def read_candidate(self, vector):
        first = tuple(np.flatnonzero(vector[:self.n]))
        second = tuple(np.flatnonzero(vector[self.n:]))
        return first, second

    def verify(self, group_labels, budgets):
        first, second = group_labels
        if set(first) & set(second):
            raise ValueError("Projection witness reuses a label")
        for group, (labels, size, ceiling) in enumerate(zip(group_labels, self.lengths, budgets)):
            _, literal = self.orbits[group]
            literal.verify_witness(labels, size, ceiling, True)
            counts = Counter(r for x in labels for r in literal.sets[x])
            if max(counts.values(), default=0) > ceiling:
                raise ValueError("Projection witness exceeds time-residue capacity")

    def proposed_cut(self, keys, budgets, matrix, bounds, remaining):
        if remaining <= 1:
            return None
        # Farkas search only proposes multipliers. The acceptance check below is integer exact.
        equalities = vstack((matrix.T, bounds[np.newaxis, :]), format="csc")
        rhs = np.r_[np.zeros(matrix.shape[1]), -1.0]
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message="Unrecognized options detected")
            solution = linprog(
                np.zeros(matrix.shape[0]), A_eq=equalities, b_eq=rhs, bounds=(0, None), method="highs",
                options={"time_limit": min(remaining, 8), "threads": 1},
            )
        if solution.status != 0:
            return None
        weights = [max(0, round(float(x) * 1_000_000)) for x in solution.x]
        terms = Counter()
        upper = 0
        used = []
        for weight, key in zip(weights, keys):
            if weight == 0:
                continue
            original = self.coefficients(key, budgets)
            independent = self.coefficients(key, budgets, audit=True)
            if original != independent:
                raise ValueError("Independent projected row differs")
            columns, sign, bound = independent
            upper += weight * bound
            for col in columns:
                terms[col] += weight * sign
            used.append((weight, key))
        lower = sum(min(0, coefficient) for coefficient in terms.values())
        if upper >= lower:
            return None
        return {"rows": used, "integer_upper": upper, "box_lower": lower}

    def solve(self, budgets, seconds=CELL_CPU):
        started = time.process_time()
        keys = self.initial_rows(budgets)
        reject_count = 0
        status = "UNKNOWN"
        detail = "round_cap"
        witness = None
        certificate = None
        rounds = 0
        costs = np.asarray([
            (size / self.lengths[group]) ** 2 for group, (orbit, _) in enumerate(self.orbits) for size in orbit.sizes
        ])
        for rounds in range(1, MAX_ROUNDS + 1):
            remaining = seconds - (time.process_time() - started)
            if remaining <= 0.1:
                detail = "CPU"
                break
            matrix, bounds = self.matrix(keys, budgets)
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore", message="Unrecognized options detected")
                result = milp(
                    costs, integrality=np.ones(2 * self.n), bounds=Bounds(0, 1),
                    constraints=LinearConstraint(matrix, -np.inf, bounds),
                    options={"time_limit": min(15, remaining), "threads": 1},
                )
            if result.x is None:
                detail = f"numerical_status_{result.status}"
                if result.status == 2:
                    remain = seconds - (time.process_time() - started)
                    certificate = self.proposed_cut(keys, budgets, matrix, bounds, remain)
                    if certificate is not None:
                        status, detail = "INFEASIBLE_PROJECTION", "integer_certificate"
                break
            rounded = np.rint(result.x).astype(np.int64)
            if np.max(np.abs(rounded - result.x)) > 1e-5 or not np.all(matrix @ rounded <= bounds):
                raise ValueError("Solver result failed exact integer feasibility check")
            candidate = self.read_candidate(rounded)
            violations = []
            for group, (labels, ceiling) in enumerate(zip(candidate, budgets)):
                orbit, _ = self.orbits[group]
                violations.extend(
                    ("triple", group, *map(int, triple)) for triple in combinations(labels, 3)
                    if orbit.triple_min(triple) > ceiling
                )
            if not violations:
                self.verify(candidate, budgets)
                witness = [list(map(int, labels)) for labels in candidate]
                status, detail = "FEASIBLE_PROJECTION", "independent_witness"
                break
            keys.extend(violations)
            reject_count += 1
        elapsed = time.process_time() - started
        if elapsed > seconds and status != "UNKNOWN":
            status, detail, witness, certificate = "UNKNOWN", "CPU", None, None
        return {"budgets": budgets, "status": status, "reason": detail, "witness": witness,
                "certificate": certificate, "rounds": rounds, "rejected_candidates": reject_count,
                "rows": len(keys), "cpu_seconds": elapsed}


def tiny_controls():
    rng = random.Random(SEED)
    lengths = (3, 4)
    menus = [
        [{0, 1} for _ in range(8)],
        [{x % 5, (x + 2) % 7} for x in range(8)],
        [set(rng.sample(range(11), 1 + x % 4)) for x in range(8)],
    ]
    completed = []
    for case, times in enumerate(menus):
        model = Membership(times, lengths)
        for budgets in ((2, 2), (2, 3), (3, 3), (3, 4)):
            feasible = 0
            for first in combinations(range(8), lengths[0]):
                for second in combinations(sorted(set(range(8)) - set(first)), lengths[1]):
                    try:
                        model.verify((first, second), budgets)
                    except ValueError:
                        continue
                    feasible += 1
            row = model.solve(budgets, seconds=8)
            if feasible and row["status"] != "FEASIBLE_PROJECTION":
                raise ValueError("Feasible tiny coupled projection missed")
            if not feasible and row["status"] == "FEASIBLE_PROJECTION":
                raise ValueError("False feasible tiny coupled projection")
            completed.append({"case": case, "oracle_witnesses": feasible, **row})
    return completed


def legal_controls():
    rng = random.Random(SEED + 99)
    completed = []
    for case in range(2):
        assigned = rng.sample(range(82), 72)
        planted = (assigned[:35], assigned[35:])
        times = [set(range(30)) for _ in range(82)]
        for labels, length in zip(planted, EYE_LENGTHS):
            support = rng.sample(range(length), 8)
            for origin, label in enumerate(labels):
                times[label] = {(r - origin) % length + repeat * length for r in support for repeat in range(3)}
        model = Membership(times, EYE_LENGTHS)
        model.verify(planted, (8, 8))
        row = model.solve((8, 8), seconds=20)
        if row["status"] != "FEASIBLE_PROJECTION":
            raise ValueError("Supplied legal group allocation was lost")
        completed.append({"case": case, **row})
    return completed


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (CAP_CPU, CAP_CPU))
    started, wall = time.process_time(), time.monotonic()
    screen.write("coupled_started", {
        "utc": screen.stamp(), "process_cpu_cap_seconds": CAP_CPU, "cell_cpu_cap_seconds": CELL_CPU,
        "max_candidate_rounds": MAX_ROUNDS, "seed": SEED, "menu": EYE_MENU,
        "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    })
    tiny = tiny_controls()
    plants = legal_controls()
    screen.write("coupled_controls", {"utc": screen.stamp(), "tiny": tiny, "plants": plants})

    normal = json.loads((screen.OUTPUT / "primary.json").read_text())["normalization"]
    frames = {int(label): ticks for label, ticks in normal["time_sets"].items()}
    labels = sorted(frames)
    times = [frames[x] for x in labels]
    model = Membership(times, EYE_LENGTHS)
    rows = []
    for budgets in EYE_MENU:
        row = model.solve(budgets)
        if row["witness"] is not None:
            row["witness"] = [[labels[i] for i in group] for group in row["witness"]]
        rows.append(row)
        print(json.dumps({k: v for k, v in row.items() if k not in ("witness", "certificate")}), flush=True)
    screen.write("coupled", {"utc": screen.stamp(), "rows": rows, "label_order": labels,
                             "cpu_seconds": time.process_time() - started, "wall_seconds": time.monotonic() - wall})


if __name__ == "__main__":
    main()
