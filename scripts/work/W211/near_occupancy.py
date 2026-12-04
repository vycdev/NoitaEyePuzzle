"""Test whether a 71-member relaxation attains the exact occupancy upper bound."""

from collections import Counter
from contextlib import ExitStack
from itertools import combinations
import sys
import time

from projection import LENGTHS, MENU, finish, guard, library, limited, load, timed_sets
from attribution import check_local
from followup import QuartetModel, ToyAccess
from replay import QuartetAccess
from triple_retry import propose


class RelaxedOccupancy(QuartetModel):
    def __init__(self, times, lengths, lib, stack, deadline):
        super().__init__(times, lengths, lib, stack, deadline)
        self.target_sizes = lengths

    def coefficients(self, key, budgets, audit=False):
        columns, value, bound = super().coefficients(key, budgets, audit)
        if key[0] == "size":
            bound = value * self.target_sizes[key[1]]
        return columns, value, bound


def complete(model, budgets):
    triples = model.complete_triples(budgets)
    quartets = model.complete_quartets(budgets)
    seeds = [[], []]
    for kind, group, *chosen in model.extra:
        if kind == "quartet":
            seeds[group].append(tuple(chosen))
    return {"triples": triples, "quartets": quartets, "lifted": model.lift(seeds)}


def qualify(lib, deadline, solver=propose):
    ticks = [{0, 1}] * 4 + [{2}] + [set(range(5))] * 4
    lengths, budgets = (4, 5), (4, 4)
    literal = ToyAccess(ticks, lengths, budgets)
    output = []
    with ExitStack() as stack:
        model = RelaxedOccupancy(ticks, lengths, lib, stack, deadline)
        complete(model, budgets)
        for sizes, expected in (((3, 5), False), ((4, 4), True)):
            truth = []
            for first in combinations(range(len(ticks)), sizes[0]):
                for second in combinations(sorted(set(range(len(ticks))).difference(first)), sizes[1]):
                    groups = (first, second)
                    for g, group in enumerate(groups):
                        clock = Counter(r for label in group for r in literal.residues[g][label])
                        if max(clock.values()) > budgets[g] or any(
                            not literal.fits(g, subset)
                            for arity in range(2, min(len(group), 4) + 1)
                            for subset in combinations(group, arity)
                        ):
                            break
                    else:
                        truth.append(groups)
            model.target_sizes = sizes
            candidate, stats = solver(model, budgets, deadline)
            if bool(truth) != expected or (truth and candidate not in truth) or (
                    not truth and stats["solver_status"] != "INFEASIBLE"):
                raise ValueError("Relaxed Boolean toy differs from direct enumeration")
            output.append({"occupancy": sizes, "literal_memberships": len(truth), **stats})
    return output


def main(index, cap):
    start, wall, deadline = limited(cap)
    budgets = MENU[index]
    claim = load("occupancy")["inequalities"][index]
    weights = claim["occupancy_weights"]
    if claim["status"] != "EXACT" or weights[0] != weights[1] or claim["upper"] // weights[0] != 71:
        raise ValueError("Missing exact 71-member ceiling")
    times = timed_sets()
    labels = sorted(times)
    lib = library()
    result = {"status": "UNKNOWN", "ceilings": [10, *budgets], "attempts": [],
              "controls": qualify(lib, deadline)}
    try:
        with ExitStack() as stack:
            model = RelaxedOccupancy([times[label] for label in labels], LENGTHS, lib, stack, deadline)
            result["menu"] = complete(model, budgets)
            for sizes in ((34, 37), (35, 36)):
                model.target_sizes = sizes
                candidate, stats = propose(model, budgets, min(time.process_time() + 42, deadline - 12))
                result["attempts"].append({"occupancy": sizes, **stats})
                if candidate is None:
                    continue
                if len(candidate) != 2 or set(candidate[0]) & set(candidate[1]):
                    raise ValueError("Relaxed occupancy witness overlaps")
                audit = QuartetAccess(times, labels, budgets, deadline)
                replay = [check_local(audit, group, members, sizes[group], budgets[group], deadline)
                          for group, members in enumerate(candidate)]
                guard(deadline)
                result.update(status="EXACT_MAXIMUM_71", occupancy=sizes, replays=replay,
                              witness=[[labels[label] for label in members] for members in candidate])
                break
        guard(deadline)
    except TimeoutError as error:
        result["reason"] = str(error)
    finish(f"near_occupancy_{index}", result, start, wall)


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
