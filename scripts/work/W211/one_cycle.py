"""Attribute verified total-46 exclusions to each retained quartet side."""

from contextlib import ExitStack
from itertools import combinations
import time
import sys

from projection import LENGTHS, MENU, finish, guard, library, limited, load, timed_sets
from followup import QuartetModel
from one_side import one_side, proof_uses_only, qualify
from quartets import inspect_proof
from reduce_rows import complete_farkas, reduced
from replay import QuartetAccess
from triple_retry import propose


def inspect_membership(candidate, model, budgets, times, labels, retained, deadline):
    witness = [[labels[index] for index in group] for group in candidate]
    audit = QuartetAccess(times, labels, budgets, deadline)
    pair_triples = audit.witness(witness)
    retained_quartets = 0
    for part in combinations(candidate[retained], 4):
        if retained_quartets % 128 == 0:
            guard(deadline, "retained quartet replay CPU cap")
        if audit.literal[retained].exhaust(part, budgets[retained]) is None:
            return None
        retained_quartets += 1
    omitted = 1 - retained
    for i, part in enumerate(combinations(candidate[omitted], 4)):
        if i % 128 == 0:
            guard(deadline, "omitted quartet replay CPU cap")
        positive = model.native[omitted].fits(part, budgets[omitted])
        audit.literal[omitted].replay(part, budgets[omitted], positive)
        if positive is None:
            return {"witness": witness, "pairs_and_triples": pair_triples,
                    "retained_quartets": retained_quartets, "omitted_quartets_until_failure": i + 1,
                    "first_omitted_conflict": [labels[index] for index in part]}
    raise ValueError("A one-sided member appears to contradict the verified full exclusion")


def attempt(model, times, labels, budgets, retained, deadline, result):
    def accept(proof, candidate):
        if proof is not None:
            if not proof_uses_only(proof, retained):
                raise ValueError("Ablation certificate uses an omitted quartet row")
            verified = inspect_proof(proof, times, labels, budgets, deadline)
            result.update(status="INFEASIBLE_PROJECTION", integer_replay=verified)
            return True
        if candidate is not None:
            verified = inspect_membership(candidate, model, budgets, times, labels, retained, deadline)
            if verified is not None:
                result.update(status="FEASIBLE_ONE_CYCLE_PROJECTION", **verified)
                return True
        return False

    current = time.process_time()
    search = reduced(model, budgets, min(current + 45, deadline - 12))
    proof, candidate = search.pop("proof", None), search.pop("witness", None)
    result["attempts"].append({"method": "reduced weighted proof", **search})
    if proof is not None and accept(proof, None):
        return
    if candidate is not None:
        try:
            if accept(None, candidate):
                return
        except ValueError as error:
            # The reduced search can return a point with an omitted triple row.
            # Treat it as a rejected proposal and advance to the complete model.
            result["attempts"][-1]["rejected_candidate"] = str(error)
    if guard(deadline) > 15:
        current = time.process_time()
        candidate, stats = propose(model, budgets, min(current + 55, deadline - 12))
        result["attempts"].append({"method": "full Boolean membership", **stats})
        if accept(None, candidate):
            return
    if guard(deadline) > 15:
        search = complete_farkas(model, budgets, deadline - 9)
        proof = search.pop("proof", None)
        result["attempts"].append({"method": "full root Farkas", **search})
        if accept(proof, None):
            return
    result["reason"] = "bounded search found neither a literal survivor nor an exact certificate"


def main(index):
    start, wall, deadline = limited(300)
    primary = load(f"split_{index}")
    if primary["status"] != "INFEASIBLE_PROJECTION" or index not in range(4):
        raise SystemExit("One-cycle comparison requires a new primary split exclusion")
    budgets = MENU[index]
    primary_proof = primary["integer_replay"]["proof"]
    times = timed_sets()
    labels = sorted(times)
    lib = library()
    result = {"status": "UNKNOWN", "ceilings": [10, *budgets], "controls": qualify(lib), "arms": []}
    try:
        with ExitStack() as stack:
            model = QuartetModel([times[x] for x in labels], LENGTHS, lib, stack, deadline)
            result["triples"] = model.complete_triples(budgets)
            result["quartets"] = model.complete_quartets(budgets)
            seeds = [[], []]
            for kind, group, *chosen in model.extra:
                if kind == "quartet":
                    seeds[group].append(tuple(chosen))
            result["lifted"] = model.lift(seeds)
            full = model.extra
            for retained, length in enumerate(LENGTHS):
                begin = time.process_time()
                arm_deadline = min(deadline, begin + 117)
                arm = {"retained_length": length, "status": "UNKNOWN", "attempts": []}
                result["arms"].append(arm)
                try:
                    if proof_uses_only(primary_proof, retained):
                        verified = inspect_proof(primary_proof, times, labels, budgets, arm_deadline)
                        arm.update(status="INFEASIBLE_PROJECTION", inherited=verified["sha256"],
                                   proof_rows=verified["rows"], literal_conflicts=verified["local_conflicts"])
                    else:
                        model.extra = one_side(full, retained)
                        attempt(model, times, labels, budgets, retained, arm_deadline, arm)
                    guard(arm_deadline)
                except TimeoutError as error:
                    arm.update(status="UNKNOWN", reason=str(error))
                arm["cpu_seconds"] = time.process_time() - begin
                print(f"Split {index}, retained {length}: {arm['status']}", flush=True)
        guard(deadline)
        if all(arm["status"] != "UNKNOWN" for arm in result["arms"]):
            result["status"] = "COMPLETE"
    except TimeoutError as error:
        result["reason"] = str(error)
    finish(f"one_cycle_{index}", result, start, wall)


if __name__ == "__main__":
    main(int(sys.argv[1]))
