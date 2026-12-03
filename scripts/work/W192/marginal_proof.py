"""Seek a replayable integer proof for the unresolved length-37 marginal."""

from collections import Counter
from contextlib import ExitStack
import resource
import time

from common import MENU, guard, load_native, placement, read, write

from attribution import MarginalModel, check_local, prepare_local
from closeout import invert_csv
from followup import ToyAccess
from reduce_rows import reduced
from replay import QuartetAccess


class ProofMarginalModel(MarginalModel):
    def matrix(self, keys, budgets):
        matrix, bounds = super().matrix(keys, budgets)
        return matrix[:, :self.n], bounds


def remap(proof, count):
    """Map the sole solver group to length 37 in the common literal verifier."""
    if "cut" not in proof:
        column = proof["column"]
        if not 0 <= column < count or len(proof["children"]) != 2:
            raise ValueError("Invalid one-group branch")
        return {"column": column + count, "children": [remap(c, count) for c in proof["children"]]}
    rows = []
    for weight, key in proof["cut"]["rows"]:
        kind, group, *args = key
        if group != 0 or kind == "disjoint":
            raise ValueError("Certificate depends on cross-cycle membership")
        if kind in {"box", "fix"}:
            column, bound = args
            if not 0 <= column < count:
                raise ValueError("Certificate row refers to an inactive variable")
            new_key = (kind, 0, column + count, bound)
        else:
            new_key = (kind, 1, *args)
        rows.append((weight, new_key))
    return {"cut": {**proof["cut"], "rows": rows}}


def solve(times, length, budget, checker, library, deadline):
    result = {"length": length, "ceiling": budget, "status": "UNKNOWN"}
    with ExitStack() as stack:
        model = ProofMarginalModel(times, (length,), library, stack, deadline)
        result.update(prepare_local(model, budget))
        proof_deadline = time.process_time() + guard(deadline) * 0.8
        attempt = reduced(model, (budget,), proof_deadline)
        proof, candidate = attempt.pop("proof", None), attempt.pop("witness", None)
        result["search"] = attempt
        if proof is not None:
            exact = remap(proof, len(times))
            counts = Counter()
            checker.verify(exact, {}, counts)
            result.update(status="INFEASIBLE_MARGINAL", proof=exact, literal_replay=dict(counts),
                          literal_conflicts=dict(checker.checked))
        elif candidate is not None:
            try:
                counts = check_local(checker, 1, candidate[0], length, budget, deadline)
            except ValueError as error:
                result["reason"] = str(error)
            else:
                result.update(status="FEASIBLE_MARGINAL", witness=candidate[0], **counts)
    guard(deadline)
    return result


def main():
    started = time.process_time()
    closeout = read("closeout")
    used = closeout["quartet_cpu_before_replay"] + closeout["cpu_seconds"]
    used += sum(read(name)["cpu_seconds"] for name in ("attribution", "triple_retry", "census", "capacity"))
    cap = min(300, 2400 - used)
    if cap < 1:
        return
    deadline = started + cap
    resource.setrlimit(resource.RLIMIT_CPU, (int(cap) + 2, int(cap) + 2))
    library = load_native()
    result = {"status": "UNKNOWN", "controls": []}
    try:
        tiny = [{0, 1}] * 4 + [{2}] + [set(range(5))] * 4
        for budget, expected in ((4, "INFEASIBLE_MARGINAL"), (5, "FEASIBLE_MARGINAL")):
            access = ToyAccess(tiny, (4, 5), (4, budget))
            trial = solve(tiny, 5, budget, access, library, deadline)
            if trial["status"] != expected:
                raise ValueError("One-group proof method disagrees with the marginal toy")
            result["controls"].append({"budget": budget, "status": trial["status"]})
        times, _ = invert_csv()
        labels = sorted(times)
        access = QuartetAccess(times, labels, MENU[-1], deadline)
        outcome = solve([times[x] for x in labels], 37, 16, access, library, deadline)
        if outcome["status"] == "FEASIBLE_MARGINAL":
            outcome["witness"] = [labels[x] for x in outcome["witness"]]
        result.update(outcome)
    except TimeoutError as error:
        result["reason"] = str(error)
    result.update(utc=placement.stamp(), cpu_seconds=time.process_time() - started)
    write("marginal_proof", result)


if __name__ == "__main__":
    main()
