"""Use a three-cycle occupancy bottleneck to qualify the full cut-and-proof pipeline."""

from contextlib import ExitStack
from itertools import combinations
import time

from controls import (TINY_LENGTHS, TinyMembership, encoded_members, exhaustive_members,
                      exhaustive_menu)
from membership import Glucose4, build_formula, model_member, replay_cnf, solve
from origins import LiteralOrigins, load_literal_library, prior
from run import cpu, load_offsets, write_receipt

TICKS = [{0, 1}] * 6 + [{2}, {0}, {1}, {2}]
MENU = ((5, 2), (6, 2), (7, 2), (6, 3), (7, 3))


def incremental_closure(states, literal, native, deadline):
    projected = {groups for groups, bad in states.items()
                 if all(value is None or value > 4 for value in bad)}
    if not projected or any(bad != [5, None] for groups, bad in states.items() if groups in projected):
        raise ValueError("The coupled negative control failed its prespecified premises")
    ceiling = (5, 2)
    with ExitStack() as stack:
        model = TinyMembership(TICKS, TINY_LENGTHS, native, stack, deadline)
        model.complete_triples(ceiling)
        model.complete_quartets(ceiling)
        keys = model.initial_rows(ceiling)
        formula = build_formula(model, keys, ceiling)
        origin = stack.enter_context(LiteralOrigins(literal, TICKS, 7, 5))
        solver = stack.enter_context(Glucose4(bootstrap_with=formula.clauses, with_proof=True))
        cuts = []
        seen_members = set()
        while solve(solver, deadline)[0]:
            member = model_member(solver, len(TICKS))
            if member in seen_members or member not in projected:
                raise ValueError("Solver proposed a nonmember or returned a previous member")
            seen_members.add(member)
            block = next(subset for subset in combinations(member[0], 5) if not origin.fits(subset))
            if any(row["block"] == block for row in cuts):
                raise ValueError("Incremental solver failed to enforce a prior cut")
            cuts.append({"member": member, "block": block, "cover": origin.cover(block)})
            offset = len(formula.clauses)
            formula.append_row(model.coefficients(("quint", 0, *block), ceiling))
            solver.append_formula(formula.clauses[offset:])
        if any(not any(set(cut["block"]) <= set(group[0]) for cut in cuts) for group in projected):
            raise ValueError("Cut list fails the independent exhaustive membership cover")
        proof = solver.get_proof()
        replay = replay_cnf(formula.clauses, proof, formula.top, deadline)
    return {"quartet_members": len(projected), "covered_members": len(projected), "cuts": cuts,
            "terminal_proof": proof, "terminal_replay": replay}


def main():
    start, wall = cpu(), time.monotonic()
    deadline = time.process_time() + 55
    native = load_offsets()
    literal = load_literal_library()
    widths = exhaustive_menu(TICKS, TINY_LENGTHS)
    canonical = (tuple(range(7)), tuple(range(7, 10)))
    rows = []
    for ceilings in MENU:
        states = exhaustive_members(TICKS, TINY_LENGTHS, ceilings, widths)
        row = encoded_members(TICKS, TINY_LENGTHS, ceilings, states, literal, native, deadline)
        rows.append({**row, "canonical_first_failures": states[canonical]})
        if ceilings == (5, 2):
            closure = incremental_closure(states, literal, native, deadline)
        if ceilings in ((6, 2), (6, 3)) and states[canonical] != [6, None]:
            raise ValueError("Expected five-label pass and six-label fail at the same membership")
    minima = [width[chosen] for width, chosen in zip(widths, canonical, strict=True)]
    if minima != [7, 1]:
        raise ValueError("Canonical exact width disagrees with the prespecified construction")
    result = {"status": "QUALIFIED", "canonical_member": canonical, "exact_minima": minima,
              "menu": rows, "closure": closure, "cpu_seconds": cpu() - start,
              "wall_seconds": time.monotonic() - wall, "utc": prior.placement.stamp()}
    write_receipt("tiny_gap", result)


if __name__ == "__main__":
    main()
