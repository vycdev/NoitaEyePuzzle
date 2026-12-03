"""Check whether either 19-position long cycle is impossible on its own."""

from collections import Counter
from contextlib import ExitStack
from itertools import combinations
import json
import resource
import time

from followup import QuartetModel, ToyAccess
from one_side import one_side
from placement import LENGTHS, MENU, LiteralOrbit, OUTPUT, eye_inputs, load_native, sha, stamp, write
from reduce_rows import reduced
from replay import QuartetAccess, rows_used

CELL_CPU = 180


class IndependentMembership(QuartetModel):
    def initial_rows(self, budgets):
        return [row for row in super().initial_rows(budgets) if row[0] != "disjoint"]

    def verify_pair_clock(self, groups, budgets):
        self.check_membership(groups, budgets, triples=False)

    def verify(self, groups, budgets):
        self.check_membership(groups, budgets, triples=True)

    def check_membership(self, groups, budgets, triples):
        for labels, length, cap, (_, literal) in zip(groups, self.lengths, budgets, self.orbits):
            literal.verify_witness(labels, length, cap, triples)
            if max(Counter(r for label in labels for r in literal.sets[label]).values()) > cap:
                raise ValueError("An independently chosen group exceeds its clock capacity")

    def scan(self, groups, budgets, retained):
        self.verify(groups, budgets)
        orbit, audit = self.native[retained], self.literal[retained]
        budget = budgets[retained]
        examined = 0
        for chosen in combinations(groups[retained], 4):
            examined += 1
            if examined % 128 == 0:
                self.remaining()
            proposal = orbit.fits(chosen, budget)
            audit.replay(chosen, budget, proposal)
            if proposal is None:
                return False, examined
        return True, examined


def controls(library):
    expected = (([{0}] * 6, (4, 5), True),
                ([{0, 1}] * 4 + [{2}] + [set(range(5))] * 4, (4, 4), False))
    rows = []
    for ticks, budgets, admitted in expected:
        length = 5
        oracle = LiteralOrbit(ticks, length)
        survivors = [chosen for chosen in combinations(range(len(ticks)), length)
                     if all(oracle.exhaust(part, budgets[1]) is not None for part in combinations(chosen, 4))]
        if bool(survivors) != admitted:
            raise ValueError("Unexpected no-competition oracle outcome")
        with ExitStack() as stack:
            deadline = time.process_time() + 30
            model = IndependentMembership(ticks, (4, 5), library, stack, deadline)
            model.complete_triples(budgets)
            model.complete_quartets(budgets)
            model.extra = one_side(model.extra, 1)
            result = reduced(model, budgets, deadline)
            if admitted:
                witness = result.get("witness")
                if (witness is None or tuple(witness[1]) not in survivors or
                        not set(witness[0]) & set(witness[1]) or not model.scan(witness, budgets, 1)[0]):
                    raise ValueError("Relaxed projection missed the controlled overlap witness")
            else:
                proof = result.get("proof")
                if not proof or any(key[0] == "disjoint" for key in rows_used(proof)):
                    raise ValueError("Strict no-competition fixture requires a standalone contradiction")
                ToyAccess(ticks, (4, 5), budgets).verify(proof, {}, Counter())
            rows.append({"status": result["status"], "allowed_group_memberships": len(survivors)})
    return rows


def run_case(index, library, ticks, previous):
    start = time.process_time()
    labels, budgets = sorted(ticks), MENU[index]
    high = budgets.index(19)
    groups = [tuple(labels.index(label) for label in row["membership"]) for row in previous["groups"]]
    result = {"budgets": budgets, "retained_length": LENGTHS[high], "status": "UNKNOWN"}
    with ExitStack() as stack:
        model = IndependentMembership([ticks[label] for label in labels], LENGTHS, library,
                                      stack, start + CELL_CPU)
        length = LENGTHS[high]
        order = sorted(range(model.n), key=lambda x: (model.native[high].sizes[x], x))
        groups[high] = tuple(sorted(order[:length]))
        try:
            model.verify(groups, budgets)
        except ValueError as error:
            passes, checked = False, 0
            result["greedy_membership_failure"] = str(error)
        else:
            passes, checked = model.scan(groups, budgets, high)
        result["greedy_quartets_checked"] = checked
        if not passes:
            seeds = [[], []]
            seeds[high] = [tuple(labels.index(label) for label in chosen)
                           for chosen in previous["groups"][high]["conflicts"]]
            result["triples"] = model.complete_triples(budgets)
            result["quartets"] = model.complete_quartets(budgets)
            result["lifts"] = model.lift(seeds)
            model.extra = one_side(model.extra, high)
            solver = reduced(model, budgets, min(start + CELL_CPU, time.process_time() + 120))
            proof = solver.pop("proof", None)
            proposed = solver.pop("witness", None)
            result["search"] = solver
            if proof:
                if any(key[0] == "disjoint" for key in rows_used(proof)):
                    raise ValueError("Proof introduced a forbidden disjointness row")
                access = QuartetAccess(ticks, labels, budgets, start + CELL_CPU)
                counts = Counter()
                access.verify(proof, {}, counts)
                result.update(status="INFEASIBLE_PROJECTION", proof=proof, replay=dict(counts))
            elif proposed is not None:
                groups = proposed
                passes, checked = model.scan(groups, budgets, high)
        if passes:
            result.update(status="FEASIBLE_WITHOUT_DISJOINTNESS", quartets=checked,
                          shared_labels=len(set(groups[0]) & set(groups[1])),
                          witness=[[labels[x] for x in group] for group in groups])
    elapsed = time.process_time() - start
    if elapsed > CELL_CPU:
        return {"budgets": budgets, "status": "UNKNOWN", "reason": "split CPU cap", "cpu_seconds": elapsed}
    return {**result, "cpu_seconds": elapsed}


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (2 * CELL_CPU + 20, 2 * CELL_CPU + 20))
    started, wall = time.process_time(), time.monotonic()
    library = load_native()
    small = controls(library)
    _, ticks, _ = eye_inputs()
    primary = OUTPUT / "primary.json"
    previous = json.loads(primary.read_text())["rows"]
    rows = []
    for index in range(len(MENU)):
        case_start = time.process_time()
        try:
            result = run_case(index, library, ticks, previous[index])
        except TimeoutError as error:
            result = {"budgets": MENU[index], "status": "UNKNOWN", "reason": str(error),
                      "cpu_seconds": time.process_time() - case_start}
        rows.append(result)
        print(json.dumps({key: value for key, value in result.items() if key not in ("proof", "witness", "search")}),
              flush=True)
    write(OUTPUT / "no_competition.json", {"utc": stamp(), "controls": small, "rows": rows,
                                          "source_sha256": sha(__file__), "primary_sha256": sha(primary),
                                          "cpu_seconds": time.process_time() - started,
                                          "wall_seconds": time.monotonic() - wall})


if __name__ == "__main__":
    main()
