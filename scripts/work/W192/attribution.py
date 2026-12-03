"""Find concrete witnesses for the two simpler projections at the same ceilings."""

from collections import Counter
from contextlib import ExitStack
from itertools import combinations
import json
import resource
import time
import warnings

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

from common import LENGTHS, MENU, guard, load_native, placement, read, write

from closeout import invert_csv
from followup import QuartetModel, ToyAccess
from reduce_rows import complete_farkas
from replay import QuartetAccess


class MarginalModel(QuartetModel):
    """One group's necessary inequalities with no competing membership."""

    def initial_rows(self, budgets):
        return [key for key in super().initial_rows(budgets)
                if key[0] != "disjoint" and (key[0] != "box" or key[2] < self.n)]

    def propose_local(self, budget):
        keys = self.initial_rows((budget,)) + self.clique_rows((budget,))
        matrix, bounds = self.matrix(keys, (budget,))
        active = matrix[:, :self.n]
        length, = self.lengths
        native, = self.native
        objective = np.asarray([(size / length) ** 2 for size in native.sizes])
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message="Unrecognized options detected")
            result = milp(objective, integrality=np.ones(self.n), bounds=Bounds(0, 1),
                          constraints=LinearConstraint(active, -np.inf, bounds),
                          options={"time_limit": min(60, self.remaining()), "threads": 1})
        if result.x is None:
            return None, int(result.status)
        integer = np.rint(result.x).astype(np.int64)
        if max(abs(integer - result.x)) > 1e-5 or not np.all(active @ integer <= bounds):
            raise ValueError("Marginal solver did not return an exact binary assignment")
        return tuple(map(int, np.flatnonzero(integer))), int(result.status)


def prepare_local(model, budget):
    triples = model.complete_triples((budget,))
    quartets = model.complete_quartets((budget,))
    seeds = [tuple(chosen) for kind, _, *chosen in model.extra if kind == "quartet"]
    lifts = model.lift([seeds])
    return {"triples": triples, "quartets": quartets, "lifts": lifts}


def check_local(access, group, chosen, length, budget, deadline):
    if len(chosen) != length or len(set(chosen)) != length:
        raise ValueError("Marginal witness has the wrong occupancy")
    all_residues = access.residues[group]
    clock = Counter(r for x in chosen for r in all_residues[x])
    if max(clock.values()) > budget or any(len(all_residues[x]) > budget for x in chosen):
        raise ValueError("Marginal witness violates its clock capacity")
    pair_triples = 0
    for arity in (2, 3):
        for part in combinations(chosen, arity):
            if not access.fits(group, part):
                raise ValueError("Marginal witness violates a pair or triple")
            pair_triples += 1
    quartets = 0
    for part in combinations(chosen, 4):
        if quartets % 128 == 0:
            guard(deadline)
        if access.literal[group].exhaust(part, budget) is None:
            raise ValueError("Marginal witness contains an incompatible quartet")
        quartets += 1
    return {"pairs_and_triples": pair_triples, "quartets": quartets, "clock_max": max(clock.values())}


def standalone_proof(proof, group, count):
    """Translate a stand-alone row index into its original length group."""
    rows = []
    for weight, key in proof["cut"]["rows"]:
        kind, old_group, *args = key
        if old_group != 0 or kind in {"disjoint", "fix"}:
            raise ValueError("Marginal certificate depends on another group")
        if kind == "box":
            column, sign = args
            if column >= count:
                raise ValueError("Marginal proof refers to an inactive variable")
            key = (kind, 0, column + group * count, sign)
        else:
            key = (kind, group, *args)
        rows.append((weight, key))
    return {"cut": {**proof["cut"], "rows": rows}}


def qualify(library, deadline):
    ticks = [{0, 1}] * 4 + [{2}] + [set(range(5))] * 4
    controls = []
    for budget in (4, 5):
        with ExitStack() as stack:
            model = MarginalModel(ticks, (5,), library, stack, deadline)
            prepare_local(model, budget)
            checker = ToyAccess(ticks, (4, 5), (4, budget))
            truth = []
            for group in combinations(range(len(ticks)), 5):
                clock = Counter(r for x in group for r in checker.residues[1][x])
                if max(clock.values()) <= budget and all(
                    checker.literal[1].exhaust(part, budget) is not None
                    for part in combinations(group, 4)
                ):
                    truth.append(group)
            candidate, status = model.propose_local(budget)
            if candidate is None:
                if truth or status != 2:
                    raise ValueError("Marginal solver missed an admissible toy membership")
                row = complete_farkas(model, (budget,), deadline)
                proof = standalone_proof(row["proof"], 1, len(ticks))
                checker.verify(proof, {}, Counter())
            else:
                if candidate not in truth:
                    raise ValueError("Marginal solver admitted an invalid toy witness")
                check_local(checker, 1, candidate, 5, budget, deadline)
            controls.append({"ceiling": budget, "exhaustive_memberships": len(truth),
                             "numerical_status": status})
    return controls


def without_quartets(times, library, deadline):
    _, _, originals = placement.eye_inputs()
    labels = sorted(times)
    series = [times[x] for x in labels]
    rows = []
    for budgets in MENU:
        start = time.process_time()
        if budgets[0] == 16 or budgets[1] == 16:
            source, witness, _ = originals[budgets[1] == 16]
            if any(old > new for old, new in zip(source, budgets, strict=True)):
                raise ValueError("W157 regression witness lies outside this ceiling")
            candidate = witness
            info = {"method": "monotone W157 witness", "prior_ceilings": [10, *source]}
        else:
            with ExitStack() as stack:
                model = QuartetModel(series, LENGTHS, library, stack, deadline)
                triples = model.complete_triples(budgets)
                solution, status = model.propose(budgets, 60)
                candidate = None if solution is None else [[labels[x] for x in group] for group in solution]
                info = {"method": "complete triple MILP", "numerical_status": status, "triples": triples}
        row = {"ceilings": [10, *budgets], "status": "UNKNOWN", **info}
        if candidate is not None:
            audit = QuartetAccess(times, labels, budgets, deadline)
            row.update(status="FEASIBLE_TRIPLE_PROJECTION", witness=candidate,
                       pairs_and_triples=audit.witness(candidate))
        guard(deadline)
        row["cpu_seconds"] = time.process_time() - start
        rows.append(row)
        print(json.dumps({key: value for key, value in row.items() if key != "witness"}), flush=True)
    return rows


def marginals(times, library, deadline, rows):
    labels = sorted(times)
    series = [times[x] for x in labels]
    for group, length in enumerate(LENGTHS):
        for budget in range(16, 20):
            start = time.process_time()
            budgets, = (pair for pair in MENU if pair[group] == budget)
            checker = QuartetAccess(times, labels, budgets, deadline)
            row = {"length": length, "ceiling": budget, "status": "UNKNOWN"}
            with ExitStack() as stack:
                model = MarginalModel(series, (length,), library, stack, deadline)
                row.update(prepare_local(model, budget))
                candidate, status = model.propose_local(budget)
                row["numerical_status"] = status
                if candidate is not None:
                    checked = check_local(checker, group, candidate, length, budget, deadline)
                    row.update(status="FEASIBLE_MARGINAL", witness=[labels[x] for x in candidate], **checked)
                elif status == 2:
                    row["root_farkas"] = response = complete_farkas(
                        model, (budget,), min(deadline, time.process_time() + 60)
                    )
                    generated = response.pop("proof", None)
                    if generated is not None:
                        proof = standalone_proof(generated, group, len(labels))
                        tally = Counter()
                        checker.verify(proof, {}, tally)
                        row.update(status="INFEASIBLE_MARGINAL", proof=proof,
                                   proof_replay=dict(tally), literal_conflicts=dict(checker.checked))
            guard(deadline)
            row["cpu_seconds"] = time.process_time() - start
            rows.append(row)
            print(json.dumps({k: v for k, v in row.items() if k not in {"witness", "proof"}}), flush=True)
            if row["status"] == "FEASIBLE_MARGINAL":
                break


def main():
    start, wall = time.process_time(), time.monotonic()
    prior = [read(f"split_{index}") for index in range(len(MENU))]
    if any(row["status"] != "INFEASIBLE_PROJECTION" for row in prior):
        return
    closeout = read("closeout")
    if closeout["status"] != "COMPLETE":
        raise ValueError("Closeout replay is required before attribution")
    cap = min(1000, 2400 - closeout["quartet_cpu_before_replay"] - closeout["cpu_seconds"])
    if cap < 1:
        return
    resource.setrlimit(resource.RLIMIT_CPU, (int(cap) + 2, int(cap) + 2))
    library = load_native()
    deadline = start + cap
    result = {"marginals": [], "status": "UNKNOWN"}
    try:
        result["controls"] = qualify(library, deadline)
        times, _ = invert_csv()
        result["without_quartets"] = without_quartets(times, library, deadline)
        marginals(times, library, deadline, result["marginals"])
        result["status"] = "COMPLETE"
    except TimeoutError as error:
        result["reason"] = str(error)
    result.update(utc=placement.stamp(), cpu_seconds=time.process_time() - start,
                  wall_seconds=time.monotonic() - wall)
    write("attribution", result)


if __name__ == "__main__":
    main()
