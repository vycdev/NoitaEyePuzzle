"""Use quartet and triple separation at every node of the remaining split."""

from collections import Counter
from contextlib import ExitStack
from copy import deepcopy
import json
from math import ceil
import sys
import warnings

import numpy as np
from scipy.optimize import linprog

from projection_47 import (BULK, EXCLUDED, LENGTHS, MENU, SURVIVOR, complete_rows, corrupt_multiplier,
                           finish, guard, invert_csv, limited, load_native, placement, prior, quartets,
                           read, reject)
from followup import QuartetModel, ToyAccess, direct_toy
from reduce_rows import Violations
from replay import QuartetAccess


class BranchProjection:
    def __init__(self, model, budgets, deadline):
        self.model = model
        self.budgets = budgets
        self.deadline = deadline
        complete = model.extra
        model.extra = {key for key in complete if key[0] not in {"triple", "quartet"}}
        self.base = model.initial_rows(budgets) + model.clique_rows(budgets)
        model.extra = complete
        self.active = []
        self.pools = [Violations([key for key in complete if key[:2] == (kind, group)],
                                 model.columns, limit)
                      for group in range(len(budgets)) for kind, limit in (("triple", 2), ("quartet", 3))]
        self.costs = np.asarray([(size / length) ** 2 for length, orbit in zip(model.lengths, model.native)
                                 for size in orbit.sizes])
        self.stats = Counter()

    def solve_node(self, fixes):
        self.stats["nodes"] += 1
        if self.stats["nodes"] > 2_000:
            raise TimeoutError("Binary node cap")
        if self.stats["nodes"] % 100 == 0:
            print(json.dumps(dict(self.stats)), flush=True)
        while True:
            left = guard(self.deadline)
            keys = self.base + self.active + [("fix", 0, col, bit) for col, bit in fixes.items()]
            matrix, rhs = self.model.matrix(keys, self.budgets)
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore", message="Unrecognized options detected")
                answer = linprog(self.costs, A_ub=matrix, b_ub=rhs, bounds=(0, 1), method="highs",
                                 options={"time_limit": min(8, left), "threads": 1})
            self.stats["lp_calls"] += 1
            if answer.status == 2:
                cut = self.model.proposed_cut(keys, self.budgets, matrix, rhs, guard(self.deadline))
                if cut is None:
                    raise TimeoutError("LP contradiction has no exact replayable weights")
                self.stats["terminal_cuts"] += 1
                return None, {"cut": cut}
            if answer.status != 0:
                raise TimeoutError(f"Branch LP status {answer.status}")
            if max(matrix @ answer.x - rhs) > 1e-7:
                raise TimeoutError("LP point failed its active rows")
            added = [row for pool in self.pools for row in pool.select(answer.x)[0]]
            if not added:
                break
            self.active.extend(added)
            self.stats["added_rows"] += len(added)

        rounded = np.rint(answer.x).astype(np.int64)
        if max(abs(rounded - answer.x)) <= 1e-7:
            if not np.all(matrix @ rounded <= rhs):
                raise TimeoutError("Rounded point violated active rows")
            return self.model.read_candidate(rounded), None
        degrees = np.asarray(np.abs(matrix).sum(axis=0)).reshape(-1)
        column = int(max(
            (i for i, value in enumerate(answer.x) if i not in fixes and 1e-7 < value < 1 - 1e-7),
            key=lambda i: (min(answer.x[i], 1 - answer.x[i]) * degrees[i], -i),
        ))
        children = []
        for value in (0, 1):
            candidate, proof = self.solve_node({**fixes, column: value})
            if candidate is not None:
                return candidate, None
            children.append(proof)
        return None, {"column": column, "children": children}


def controls(native, deadline):
    results = []
    ticks = [{0, 1}] * 7 + [{2}, {3}, {4}]
    lengths = (5, 5)
    for budgets in ((4, 4), (5, 4)):
        truth = direct_toy(ticks, lengths, budgets)
        with ExitStack() as stack:
            model = QuartetModel(ticks, lengths, native, stack, deadline)
            model.complete_triples(budgets)
            model.complete_quartets(budgets)
            engine = BranchProjection(model, budgets, deadline)
            candidate, proof = engine.solve_node({})
            if truth:
                if candidate is None or tuple(map(tuple, candidate)) not in truth:
                    raise ValueError("Branch projection lost a tiny literal witness")
            elif proof is not None:
                checker = ToyAccess(ticks, lengths, budgets)
                checker.verify(proof, {}, Counter())
                reject(lambda: checker.verify(corrupt_multiplier(proof), {}, Counter()))
            else:
                raise ValueError("Branch projection accepted a tiny contradiction")
            results.append({"ceilings": budgets, "literal_survivors": len(truth), **engine.stats})
    return results


def store_proof(receipt, name="branch_4"):
    proof = receipt["proof"]
    if len(json.dumps(proof, separators=(",", ":")).encode()) < 950_000:
        return
    bulk = BULK / f"{name}_proof.json"
    placement.write(bulk, proof)
    receipt.pop("proof")
    receipt.update(bulk_proof=str(bulk.relative_to(prior.ROOT)), bulk_sha256=placement.sha(bulk),
                   bulk_bytes=bulk.stat().st_size)


def main():
    index = 4
    earlier = read(f"split_{index}")
    audit = read(f"audit_{index}")
    if audit["status"] != "UNKNOWN":
        raise ValueError("The branch retry applies only to the independently unresolved split")
    spent = sum(row["cpu_seconds"] + row["child_cpu_seconds"] for row in (earlier, audit))
    start, wall, deadline = limited(min(225, 400 - ceil(spent)))
    result = {"status": "UNKNOWN", "split": index, "ceilings": [10, *MENU[index]],
              "frame_sha256": earlier["frame_sha256"]}
    times, _ = invert_csv()
    if prior.times_digest(times) != earlier["frame_sha256"]:
        raise ValueError("Retry frame changed")
    labels = sorted(times)
    native = load_native()
    budgets = MENU[index]
    engine = None
    try:
        result["controls"] = controls(native, deadline)
        with ExitStack() as stack:
            model = QuartetModel([times[x] for x in labels], LENGTHS, native, stack, deadline)
            complete_rows(model, budgets, result)
            if any(json.loads(json.dumps(result[key])) != earlier[key]
                   for key in ("triples", "quartets", "lifted")):
                raise ValueError("Retry generated a different complete menu")
            engine = BranchProjection(model, budgets, deadline - 30)
            candidate, proof = engine.solve_node({})
            if candidate is not None:
                membership = tuple(tuple(int(x) for x in group) for group in candidate)
                replay = quartets.inspect_witness(membership, labels, times, budgets, deadline)
                if replay is None:
                    raise ValueError("Complete branch candidate failed literal replay")
                result.update(status=SURVIVOR, **replay)
            else:
                receipt = quartets.inspect_proof(proof, times, labels, budgets, deadline)
                store_proof(receipt)
                result.update(status=EXCLUDED, integer_replay=receipt)
    except TimeoutError as error:
        result["reason"] = str(error)
    if engine is not None:
        result["search"] = dict(engine.stats)
    finish("branch_4", result, start, wall)


def audit_retry():
    rows = [read(name) for name in ("split_4", "audit_4", "branch_4")]
    retry = rows[-1]
    spent = sum(row["cpu_seconds"] + row["child_cpu_seconds"] for row in rows)
    start, wall, deadline = limited(min(65, 400 - ceil(spent)))
    times, _ = invert_csv()
    if prior.times_digest(times) != retry["frame_sha256"] or retry["ceilings"] != [10, *MENU[4]]:
        raise ValueError("Retry receipt uses the wrong frame or ceilings")
    result = {"status": "UNKNOWN", "split": 4, "ceilings": retry["ceilings"],
              "frame_sha256": retry["frame_sha256"]}
    try:
        if retry["status"] == EXCLUDED:
            receipt = retry["integer_replay"]
            proof = receipt.get("proof")
            if proof is None:
                bulk = prior.ROOT / receipt["bulk_proof"]
                if placement.sha(bulk) != receipt["bulk_sha256"]:
                    raise ValueError("Bulk branch proof digest changed")
                proof = json.loads(bulk.read_text())
            independent = QuartetAccess(times, sorted(times), MENU[4], deadline)
            counts = Counter()
            independent.verify(proof, {}, counts)
            if dict(counts) != receipt["rows"] or prior.digest(proof) != receipt["sha256"]:
                raise ValueError("Fresh replay disagrees with the initial exact proof")
            missing = deepcopy(proof)
            missing["children"].pop()
            result.update(status=EXCLUDED, rows=dict(counts), literal_conflicts=dict(independent.checked),
                          corrupt_multiplier_rejected=reject(
                              lambda: independent.verify(corrupt_multiplier(proof), {}, Counter())),
                          missing_branch_rejected=reject(lambda: independent.verify(missing, {}, Counter())))
        else:
            result["reason"] = "No exact retry contradiction to replay"
    except TimeoutError as error:
        result["reason"] = str(error)
    finish("audit_branch_4", result, start, wall)


if __name__ == "__main__":
    if sys.argv[1:] == ["replay"]:
        audit_retry()
    else:
        main()
