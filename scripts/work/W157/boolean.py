"""Boolean coupled projection and an independent reverse-unit proof checker."""

from collections import Counter, defaultdict
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import random
import resource
import threading
import time

from pysat.solvers import Glucose3

import screen
from coupled import EYE_LENGTHS, SEED
from subsets import paired_orbits

CAP_CPU = 300
CELL_CPU = 90
CONFLICTS = 80_000
ROUNDS = 32
EYE_MENU = ((15, 15), (15, 16), (16, 15))


class Formula:
    def __init__(self, names):
        self.last = names
        self.clauses = []

    def next_variable(self):
        self.last += 1
        return self.last

    def at_most(self, literals, limit):
        """Forward count thresholds, with only true forced thresholds needed."""
        if limit < 0:
            self.clauses.append(())
            return
        if limit >= len(literals):
            return
        before = []
        for literal in literals:
            after = [self.next_variable() for _ in range(min(limit + 1, len(before) + 1))]
            self.clauses.append((-literal, after[0]))
            for j, earlier in enumerate(before):
                self.clauses.append((-earlier, after[j]))
                if j + 1 < len(after):
                    self.clauses.append((-earlier, -literal, after[j + 1]))
            before = after
        self.clauses.append((-before[-1],))


class ProofError(Exception):
    pass


class RupChecker:
    """Check that negating an offered clause leads to unit contradiction."""

    def __init__(self, clauses, names):
        self.values = [0] * (names + 1)
        self.units = []
        self.watch = defaultdict(list)
        self.empty = False
        for clause in clauses:
            self.add(clause)

    def add(self, clause):
        clause = list(dict.fromkeys(clause))
        if not clause:
            self.empty = True
        elif len(clause) == 1:
            self.units.append(clause[0])
        else:
            self.watch[clause[0]].append(clause)
            self.watch[clause[1]].append(clause)

    def value(self, literal):
        value = self.values[abs(literal)]
        return value if literal > 0 else -value

    def contradiction(self, assumptions):
        if self.empty:
            return True
        trail = []

        def push(literal):
            current = self.value(literal)
            if current == 0:
                self.values[abs(literal)] = 1 if literal > 0 else -1
                trail.append(literal)
            return current >= 0

        try:
            if not all(push(literal) for literal in assumptions) or not all(push(literal) for literal in self.units):
                return True
            for assigned in trail:
                failed = -assigned
                bucket = self.watch[failed]
                i = 0
                while i < len(bucket):
                    clause = bucket[i]
                    if clause[0] != failed:
                        clause[0], clause[1] = clause[1], clause[0]
                    other = clause[1]
                    if self.value(other) == 1:
                        i += 1
                        continue
                    replacement = next((j for j in range(2, len(clause)) if self.value(clause[j]) != -1), None)
                    if replacement is None:
                        if not push(other):
                            return True
                        i += 1
                        continue
                    clause[0], clause[replacement] = clause[replacement], clause[0]
                    bucket[i] = bucket[-1]
                    bucket.pop()
                    self.watch[clause[0]].append(clause)
            return False
        finally:
            for literal in trail:
                self.values[abs(literal)] = 0

    def verify(self, lines, deadline):
        checked, deletions = 0, 0
        for line in lines:
            if time.process_time() >= deadline:
                raise TimeoutError("RUP checker CPU budget")
            fields = line.split()
            if not fields:
                continue
            if fields[0] == "d":
                deletions += 1
                continue
            parsed = [int(x) for x in fields]
            if parsed[-1] != 0 or any(x == 0 or abs(x) >= len(self.values) for x in parsed[:-1]):
                raise ProofError("Invalid literal in Glucose proof")
            clause = parsed[:-1]
            if not self.contradiction((-lit for lit in clause)):
                raise ProofError(f"Unverified learned clause at line {checked + deletions + 1}")
            checked += 1
            if not clause:
                return checked, deletions
            self.add(clause)
        if self.contradiction(()) and time.process_time() < deadline:
            return checked + 1, deletions
        raise ProofError("No verified empty clause")


class Joint:
    def __init__(self, times, lengths):
        self.n = len(times)
        self.lengths = lengths
        self.orbits = [paired_orbits(times, length) for length in lengths]

    def key(self, group, label):
        return 1 + group * self.n + int(label)

    def formula(self, budgets):
        n = self.n
        formula = Formula(2 * n)
        formula.clauses.extend((-self.key(0, x), -self.key(1, x)) for x in range(n))
        for group, (size, budget, (_, oracle)) in enumerate(zip(self.lengths, budgets, self.orbits)):
            seen = set()
            labels = [self.key(group, x) for x in range(n)]
            formula.at_most(labels, size)
            formula.at_most([-x for x in labels], n - size)
            for x, residues in enumerate(oracle.sets):
                if len(residues) > budget:
                    seen.add(x)
                    formula.clauses.append((-self.key(group, x),))
            for residue in range(size):
                hits = [self.key(group, x) for x, values in enumerate(oracle.sets) if x not in seen and residue in values]
                formula.at_most(hits, budget)
            for (a, b), union in oracle.pair_min.items():
                if union > budget and a not in seen and b not in seen:
                    formula.clauses.append((-self.key(group, a), -self.key(group, b)))
        return formula

    def verify(self, sets, budgets):
        if set(sets[0]) & set(sets[1]):
            raise ValueError("Boolean witness reused a label")
        for (group, length, ceiling, (_, oracle)) in zip(sets, self.lengths, budgets, self.orbits):
            oracle.verify_witness(group, length, ceiling, True)
            if max(Counter(r for label in group for r in oracle.sets[label]).values(), default=0) > ceiling:
                raise ValueError("Boolean witness violates a clock residue count")

    def solve(self, budgets, cell_cpu=CELL_CPU):
        start = time.process_time()
        deadline = start + cell_cpu
        formula = self.formula(budgets)
        initial = len(formula.clauses)
        outcomes = {"budgets": budgets, "status": "UNKNOWN", "reason": "round_cap", "initial_clauses": initial}
        proof_data = None
        with Glucose3(bootstrap_with=formula.clauses, with_proof=True) as solver:
            for round_number in range(1, ROUNDS + 1):
                remaining = deadline - time.process_time()
                if remaining <= 0.1:
                    outcomes["reason"] = "CPU"
                    break
                solver.conf_budget(CONFLICTS)
                timer = threading.Timer(remaining, solver.interrupt)
                timer.start()
                try:
                    result = solver.solve_limited(expect_interrupt=True)
                finally:
                    timer.cancel()
                    timer.join()
                    solver.clear_interrupt()
                if result is None:
                    outcomes["reason"] = "solver_cap"
                    break
                if result is False:
                    lines = solver.get_proof() or []
                    try:
                        checker = RupChecker(formula.clauses, formula.last)
                        additions, deletions = checker.verify(lines, deadline)
                    except (ProofError, TimeoutError) as error:
                        outcomes["reason"] = str(error)
                    else:
                        proof_data = "\n".join(lines) + "\n"
                        outcomes.update({
                            "status": "INFEASIBLE_PROJECTION", "reason": "RUP",
                            "checked_additions": additions, "deletions_ignored": deletions,
                            "proof_sha256": hashlib.sha256(proof_data.encode()).hexdigest(),
                            "proof_bytes": len(proof_data.encode()),
                            "final_formula_sha256": hashlib.sha256(
                                json.dumps(formula.clauses, separators=(",", ":")).encode()
                            ).hexdigest(),
                        })
                    break
                model = solver.get_model()
                groups = [[x for x in range(self.n) if model[self.key(g, x) - 1] > 0] for g in range(2)]
                new_clauses = []
                for group, (labels, budget, (orbit, oracle)) in enumerate(zip(groups, budgets, self.orbits)):
                    for triple in combinations(labels, 3):
                        if orbit.triple_min(triple) > budget:
                            if oracle.triple_fits(triple, budget):
                                raise ValueError("Boolean triple cut failed independent replay")
                            new_clauses.append(tuple(-self.key(group, label) for label in triple))
                if not new_clauses:
                    self.verify(groups, budgets)
                    if time.process_time() <= deadline:
                        outcomes.update(status="FEASIBLE_PROJECTION", reason="independent_witness", witness=groups)
                    else:
                        outcomes["reason"] = "CPU"
                    break
                formula.clauses.extend(new_clauses)
                solver.append_formula(new_clauses)
        outcomes.update({"rounds": round_number, "triple_clauses": len(formula.clauses) - initial,
                         "variables": formula.last, "cpu_seconds": time.process_time() - start})
        return outcomes, proof_data


def unit_controls():
    tests = 0
    for limit in range(7):
        form = Formula(6)
        form.at_most(list(range(1, 7)), limit)
        with Glucose3(bootstrap_with=form.clauses) as solver:
            for assignment in product((False, True), repeat=6):
                assumptions = [i if bit else -i for i, bit in enumerate(assignment, start=1)]
                if solver.solve(assumptions=assumptions) != (sum(assignment) <= limit):
                    raise ValueError("Sequential cardinality encoding disagrees with literal count")
                tests += 1
    deadline = time.process_time() + 2
    checker = RupChecker([(1, 2), (-1, 2), (1, -2), (-1, -2)], 2)
    if checker.verify(["2 0", "0"], deadline)[0] != 2:
        raise ValueError("RUP strict unit proof was not accepted")
    wrong = RupChecker([(1, 2)], 2)
    try:
        wrong.verify(["1 0", "0"], deadline)
    except ProofError:
        pass
    else:
        raise ValueError("Unjustified clause was accepted")
    return tests


def controls():
    units = unit_controls()
    rng = random.Random(SEED)
    lengths = (3, 4)
    menus = [
        [{0, 1} for _ in range(8)],
        [{x % 5, (x + 2) % 7} for x in range(8)],
        [set(rng.sample(range(11), 1 + x % 4)) for x in range(8)],
    ]
    reference = json.loads((screen.OUTPUT / "coupled_controls.json").read_text())["tiny"]
    truth = {(x["case"], tuple(x["budgets"])): x["oracle_witnesses"] for x in reference}
    tiny = []
    for case, times in enumerate(menus):
        model = Joint(times, lengths)
        for budgets in ((2, 2), (2, 3), (3, 3), (3, 4)):
            answer, _ = model.solve(budgets, cell_cpu=5)
            expected = "FEASIBLE_PROJECTION" if truth[case, budgets] else "INFEASIBLE_PROJECTION"
            if answer["status"] != expected:
                raise ValueError(("Exact Boolean control disagrees", case, budgets, expected, answer))
            tiny.append({"case": case, **answer})

    plants = []
    rng = random.Random(SEED + 99)
    for case in range(2):
        assigned = rng.sample(range(82), 72)
        planted = (assigned[:35], assigned[35:])
        times = [set(range(30)) for _ in range(82)]
        for labels, length in zip(planted, EYE_LENGTHS):
            support = rng.sample(range(length), 8)
            for origin, label in enumerate(labels):
                times[label] = {(r - origin) % length + repeat * length for r in support for repeat in range(3)}
        model = Joint(times, EYE_LENGTHS)
        model.verify(planted, (8, 8))
        answer, _ = model.solve((8, 8), cell_cpu=20)
        if answer["status"] != "FEASIBLE_PROJECTION":
            raise ValueError("Supplied legal Boolean controls rejected")
        plants.append({"case": case, **answer})
    return {"cardinality_assignments": units, "tiny": tiny, "plants": plants}


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (CAP_CPU, CAP_CPU))
    started, wall = time.process_time(), time.monotonic()
    screen.write("boolean_started", {"utc": screen.stamp(), "process_cpu_cap_seconds": CAP_CPU,
                                     "cell_cpu_cap_seconds": CELL_CPU, "menu": EYE_MENU,
                                     "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})
    screen.write("boolean_controls", {"utc": screen.stamp(), **controls()})
    normal = json.loads((screen.OUTPUT / "primary.json").read_text())["normalization"]
    frames = {int(label): ticks for label, ticks in normal["time_sets"].items()}
    labels = sorted(frames)
    times = [frames[x] for x in labels]
    model = Joint(times, EYE_LENGTHS)
    rows = []
    for budgets in EYE_MENU:
        row, proof = model.solve(budgets)
        if "witness" in row:
            row["witness"] = [[labels[i] for i in group] for group in row["witness"]]
        if proof and len(proof.encode()) <= 500_000:
            filename = f"proof_{budgets[0]}_{budgets[1]}.drup"
            with (screen.OUTPUT / filename).open("x", encoding="utf-8") as file:
                file.write(proof)
            row["proof_file"] = filename
        rows.append(row)
        print(json.dumps({k: v for k, v in row.items() if k != "witness"}), flush=True)
    base = 40
    if rows[0]["status"] == "INFEASIBLE_PROJECTION":
        base += 1
        base += all(row["status"] == "INFEASIBLE_PROJECTION" for row in rows[1:])
    screen.write("boolean", {"utc": screen.stamp(), "rows": rows, "partition_support_floor": base,
                             "cpu_seconds": time.process_time() - started, "wall_seconds": time.monotonic() - wall})


if __name__ == "__main__":
    main()
