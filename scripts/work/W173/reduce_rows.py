"""Generate and independently verify a compact certificate for the remaining total-44 split."""

from collections import Counter
from contextlib import ExitStack
from itertools import chain
import json
import resource
import time
import warnings

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import vstack

from followup import QuartetModel, ToyAccess, direct_toy
from placement import LENGTHS, MENU, OUTPUT, eye_inputs, load_native, sha, stamp, write
from replay import QuartetAccess
from cliques import ProofSearch

CPU_CAP = 650
ROUND_CAP = 160
CUTS_PER_POOL = 128


class Violations:
    def __init__(self, rows, columns, rhs):
        self.rows = sorted(rows)
        self.columns = np.asarray([columns(row[1], row[2:]) for row in self.rows])
        self.limit = rhs
        self.active = np.zeros(len(rows), dtype=bool)

    def select(self, values):
        if not self.rows:
            return [], 0.0
        excess = values[self.columns].sum(axis=1) - self.limit
        bad = np.flatnonzero((~self.active) & (excess > 1e-7))
        ranking = np.lexsort((bad, -excess[bad]))
        chosen = bad[ranking[:CUTS_PER_POOL]]
        self.active[chosen] = True
        return [self.rows[i] for i in chosen], float(max(excess[bad], default=0.0))


def reduced(model, budgets, phase_deadline):
    entire = model.extra.copy()
    model.extra = {row for row in entire if row[0] not in {"triple", "quartet"}}
    pools = [Violations([row for row in entire if row[:2] == (kind, group)], model.columns, rhs)
             for group in range(len(budgets)) for kind, rhs in (("triple", 2), ("quartet", 3))]
    core = model.clique_rows(budgets)
    objective = np.asarray([(size / length) ** 2 for length, native in zip(model.lengths, model.native)
                            for size in native.sizes])
    history = []
    reason = "round cap"
    solver_result = {}
    try:
        for iteration in range(1, ROUND_CAP + 1):
            left = phase_deadline - time.process_time()
            if left <= 1:
                reason = "reduced phase CPU cap"
                break
            keys = model.initial_rows(budgets) + core
            matrix, rhs = model.matrix(keys, budgets)
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore", message="Unrecognized options detected")
                lp = linprog(objective, A_ub=matrix, b_ub=rhs, bounds=(0, 1), method="highs",
                             options={"time_limit": min(20, left), "threads": 1})
            entry = {"iteration": iteration, "rows": len(keys), "numerical_status": int(lp.status)}
            history.append(entry)
            if lp.status not in (0, 2):
                reason = f"selected-row LP status {lp.status}"
                break
            if lp.status == 0:
                if max(matrix @ lp.x - rhs) > 1e-7:
                    reason = "selected-row LP point violated an active row"
                    break
                omitted = [pool.select(lp.x) for pool in pools]
                entry["added"] = [len(cuts) for cuts, _ in omitted]
                entry["max_violation"] = [maximum for _, maximum in omitted]
                if sum(entry["added"]) > 0:
                    model.extra.update(chain.from_iterable(cuts for cuts, _ in omitted))
                    if iteration % 10 == 0:
                        print("reduced LP iteration", json.dumps(entry), flush=True)
                    continue
            remaining = phase_deadline - time.process_time()
            if remaining <= 1:
                reason = "no CPU left for exact proof extraction"
                break
            solver_result = ProofSearch(model, budgets, seconds=remaining).solve()
            reason = solver_result["status"]
            break
    finally:
        model.extra = entire
    return {"history": history, "reason": reason, **solver_result}


def complete_farkas(model, budgets, phase_deadline):
    keys = model.initial_rows(budgets) + model.clique_rows(budgets)
    matrix, bounds = model.matrix(keys, budgets)
    equalities = vstack((matrix.T, bounds[np.newaxis, :]), format="csc")
    remaining = phase_deadline - time.process_time()
    if remaining <= 1:
        return {"status": "UNKNOWN", "reason": "complete Farkas CPU cap"}
    target = np.r_[np.zeros(matrix.shape[1]), -1.0]
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Unrecognized options detected")
        result = linprog(np.zeros(matrix.shape[0]), A_eq=equalities, b_eq=target, bounds=(0, None),
                         method="highs", options={"time_limit": remaining, "threads": 1})
    if result.status != 0:
        return {"status": "UNKNOWN", "numerical_status": int(result.status)}
    weights = np.asarray([max(0, round(float(x) * 1_000_000)) for x in result.x], dtype=np.int64)
    upper = int(bounds @ weights)
    lower = sum(min(0, int(x)) for x in matrix.T @ weights)
    if upper >= lower:
        return {"status": "UNKNOWN", "reason": "rounded weights do not give an exact contradiction"}
    rows = [(int(weight), key) for weight, key in zip(weights, keys) if weight]
    return {"status": "INFEASIBLE_PROJECTION", "proof": {"cut": {
        "rows": rows, "integer_upper": upper, "box_lower": lower}}, "rows": len(keys)}


def controls(library):
    ticks = [{0, 1}] * 4 + [{2}] + [set(range(5))] * 4
    lens = (4, 5)
    rows = []
    for budgets in ((4, 4), (4, 5)):
        truth = direct_toy(ticks, lens, budgets)
        with ExitStack() as stack:
            deadline = time.process_time() + 30
            model = QuartetModel(ticks, lens, library, stack, deadline)
            model.complete_triples(budgets)
            model.complete_quartets(budgets)
            result = reduced(model, budgets, deadline)
            proof = result.get("proof")
            witness = result.get("witness")
            if truth:
                if witness is None or tuple(tuple(group) for group in witness) not in truth:
                    raise ValueError("Row generation lost the exact tiny positive")
                model.positive(witness, budgets)
            else:
                if proof is None or not any(sum(row.get("added", [])) for row in result["history"]):
                    raise ValueError("Row generation did not extract the strict tiny contradiction")
                audit = ToyAccess(ticks, lens, budgets)
                counts = Counter()
                audit.verify(proof, {}, counts)
                if counts["row_quartet"] == 0:
                    raise ValueError("Tiny row generation never used the decisive quartet")
            rows.append({"budgets": budgets, "literal_survivors": len(truth),
                         "rounds": len(result["history"]), "status": result["status"]})
    return rows


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_CAP + 5, CPU_CAP + 5))
    start, wall = time.process_time(), time.monotonic()
    library = load_native()
    toy = controls(library)
    print("reduced-row tiny controls passed", json.dumps(toy), flush=True)
    budgets = MENU[0]
    _, ticks, _ = eye_inputs()
    labels = sorted(ticks)
    receipt = OUTPUT / "primary.json"
    original = json.loads(receipt.read_text())["rows"][0]
    seeds = [[tuple(labels.index(label) for label in chosen) for chosen in row["conflicts"]]
             for row in original["groups"]]
    result = {"budgets": budgets, "status": "UNKNOWN", "controls": toy,
              "primary_sha256": sha(receipt), "source_sha256": sha(__file__)}
    with ExitStack() as stack:
        model = QuartetModel([ticks[label] for label in labels], LENGTHS, library, stack, start + CPU_CAP)
        try:
            result["triples"] = model.complete_triples(budgets)
            result["quartets"] = model.complete_quartets(budgets)
            result["lifted"] = model.lift(seeds)
            reduced_end = time.process_time() + 420
            solution = reduced(model, budgets, reduced_end)
            proof = solution.pop("proof", None)
            witness = solution.pop("witness", None)
            result["reduced"] = solution
            if witness is not None:
                candidate = tuple(tuple(group) for group in witness)
                try:
                    checked, hashes = model.positive(candidate, budgets)
                except ValueError as error:
                    solution["invalid_proposal"] = str(error)
                else:
                    result.update(status="FEASIBLE_QUARTET_PROJECTION", checked_quartets=checked,
                                  witness=[[labels[x] for x in group] for group in candidate],
                                  placement_sha256=hashes)
            phase_end = min(model.deadline, time.process_time() + 180)
            if proof is None and result["status"] == "UNKNOWN":
                fallback = complete_farkas(model, budgets, phase_end)
                proof = fallback.pop("proof", None)
                result["complete_farkas"] = fallback
            if proof is not None:
                counts = Counter()
                access = QuartetAccess(ticks, labels, budgets, phase_end)
                access.verify(proof, {}, counts)
                model.remaining()
                result.update(status="INFEASIBLE_PROJECTION", proof=proof, replay=dict(counts),
                              replay_quartets=dict(access.checked))
        except TimeoutError as error:
            result.update(status="UNKNOWN", reason=str(error))
    result.update(utc=stamp(), cpu_seconds=time.process_time() - start, wall_seconds=time.monotonic() - wall)
    write(OUTPUT / "reduced_0.json", result)
    print(json.dumps({key: value for key, value in result.items() if key not in ("proof", "reduced")} ),
          flush=True)


if __name__ == "__main__":
    main()
