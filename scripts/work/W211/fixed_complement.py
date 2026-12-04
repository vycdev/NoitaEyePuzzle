"""Look for lower-arity complements to already verified retained quartets."""

from contextlib import ExitStack
from itertools import combinations
import time

from projection import LENGTHS, MENU, finish, guard, library, limited, load, timed_sets
from attribution import MarginalModel, check_local
from followup import ToyAccess
from replay import QuartetAccess
from triple_retry import propose


def select_other(complement, series, length, ceiling, lib, deadline):
    with ExitStack() as stack:
        model = MarginalModel(series, (length,), lib, stack, deadline)
        menu = model.complete_triples((ceiling,))
        candidate, stats = propose(model, (ceiling,), min(time.process_time() + 18, deadline - 7))
    if candidate is None:
        return None, {"menu": menu, **stats}
    return [complement[x] for x in candidate[0]], {"menu": menu, **stats}


def qualify(lib, deadline):
    times = [{0, 1}] * 4 + [{2}] + [set(range(5))] * 4
    labels = list(range(5))
    result = []
    for ceiling in (3, 4):
        literal = ToyAccess(times, (4, 5), (4, ceiling))
        truth = max(sum(residue in literal.residues[1][label] for label in labels)
                    for residue in range(5)) <= ceiling and all(
            literal.fits(1, part) for part in combinations(labels, 3)
        )
        other, stats = select_other(labels, times[:5], 5, ceiling, lib, deadline)
        if bool(other) != truth or (not truth and stats["solver_status"] != "INFEASIBLE"):
            raise ValueError("Fixed complement disagrees with the direct tiny result")
        result.append({"ceiling": ceiling, "compatible": truth, **stats})
    return result


def eligible_memberships(retained, budget, marginals, cells):
    original = marginals[retained]
    already = {tuple(original)}
    yield "W192 marginal", original
    for index, cell in enumerate(cells):
        if MENU[index][retained] > budget:
            continue
        arm = next((row for row in cell["arms"] if row["retained_length"] == LENGTHS[retained]), None)
        if arm is not None and arm["status"] == "FEASIBLE_ONE_CYCLE_PROJECTION":
            members = arm["witness"][retained]
            if tuple(members) not in already:
                already.add(tuple(members))
                yield f"W211 one-sided split {index}", members


def replay(witness, times, labels, budgets, retained, deadline):
    audit = QuartetAccess(times, labels, budgets, deadline)
    pair_triples = audit.witness(witness)
    retained_members = tuple(labels.index(label) for label in witness[retained])
    counts = check_local(audit, retained, retained_members, LENGTHS[retained], budgets[retained], deadline)
    omitted = 1 - retained
    omitted_members = tuple(labels.index(label) for label in witness[omitted])
    for i, part in enumerate(combinations(omitted_members, 4), start=1):
        if i % 128 == 0:
            guard(deadline, "fixed complement witness CPU cap")
        if audit.literal[omitted].exhaust(part, budgets[omitted]) is None:
            return {"pairs_and_triples": pair_triples, "retained_quartets": counts["quartets"],
                    "omitted_quartets_until_failure": i,
                    "first_omitted_conflict": [labels[x] for x in part]}
    raise ValueError("Complement contradicts the verified two-sided exclusion")


def main():
    start, wall, deadline = limited(150)
    cells = [load(f"one_cycle_{index}") for index in range(4)]
    times = timed_sets()
    labels = sorted(times)
    marginals = [row["witness"] for row in load("comparison")["marginal_witnesses"]]
    lib = library()
    result = {"status": "UNKNOWN", "controls": qualify(lib, deadline), "arms": []}
    try:
        for index, (budgets, cell) in enumerate(zip(MENU, cells)):
            for retained, arm in enumerate(cell["arms"]):
                if arm["status"] != "UNKNOWN":
                    continue
                row = {"split": index, "retained_length": LENGTHS[retained],
                       "status": "UNKNOWN", "attempts": []}
                result["arms"].append(row)
                for source, members in eligible_memberships(retained, budgets[retained], marginals, cells):
                    guard(deadline, "fixed complement stage CPU cap")
                    remaining = sorted(set(labels).difference(members))
                    omitted = 1 - retained
                    other, stats = select_other(remaining, [times[x] for x in remaining],
                                                LENGTHS[omitted], budgets[omitted], lib, deadline)
                    row["attempts"].append({"source": source, **stats})
                    if other is None:
                        continue
                    witness = [members, other] if retained == 0 else [other, members]
                    verified = replay(witness, times, labels, budgets, retained, deadline)
                    guard(deadline)
                    row.update(status="FEASIBLE_ONE_CYCLE_PROJECTION", witness=witness, **verified)
                    break
        result["status"] = "COMPLETE"
    except TimeoutError as error:
        result["reason"] = str(error)
    finish("fixed_complement", result, start, wall)


if __name__ == "__main__":
    main()
