"""Exact distance queries over compact L1249 legality, with no text scoring."""
import argparse
from pathlib import Path

from pf1474_common import awake, load, write

from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical300

from cg1426_pool import MeteredFormula, NativeCounts, ProjectedModel, peak_rss
from cl1466_engine import load_case
from cl1466_lean import compact_layout
from nm1399_run import physical
from sc1409_replay_io import text_hash
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import FixedValues, SEED


def hidden_positions(case):
    return tuple((m, i) for m, row in enumerate(case.crib)
                 for i, letter in enumerate(row) if letter is None)


def distance(hidden, left, right):
    return sum(left[m][i] != right[m][i] for m, i in hidden)


def validate_reference(case, text):
    for crib, body in zip(case.crib, text, strict=True):
        for known, letter in zip(crib, body, strict=True):
            assert 0 <= letter < case.a and (known is None or known == letter)


def add_distance(encoding, reference, radius):
    """An emission is one-hot. The negated candidate literal means a difference.

    Visits to a shared edge appear once per position in the cardinality
    constraint, as they do in plaintext Hamming distance.
    """
    validate_reference(encoding.case, reference)
    formula = encoding.formula
    if encoding.names is None:
        return
    literals = [-encoding.letters[encoding.paths[m][i+1]].get(reference[m][i], FALSE)
                for m, i in hidden_positions(encoding.case)]
    minimum = radius + 1 - literals.count(TRUE)
    variable = [lit for lit in literals if abs(lit) != 1]
    with formula.section("hidden_distance"):
        if minimum > len(variable):
            formula.add()
        elif minimum > 0:
            card = CardEnc.atleast(variable, bound=minimum, top_id=formula.variables,
                                  encoding=EncType.seqcounter)
            for _ in range(formula.variables, card.nv):
                formula.fresh()
            for clause in card.clauses:
                formula.raw(clause)


def build(solver, case, root):
    # Compact transport throughout keeps the full eager suffix within memory.
    # The baseline's lazy blocking loop, text limit and phase hints are absent.
    kind, args, _, _, _ = compact_layout("adaptive", case, root)
    formula = MeteredFormula(solver)
    encoded = kind(formula, case, root, *args)
    encoded.prepare("A")
    return encoded


def witness(encoding, values):
    key, pushes = encoding.candidate(values)
    text, failures = encoding.trace(key, pushes, values)
    assert not failures
    case = encoding.case
    physical(case.packet(), key, text, case.names, case.moves)
    return dict(key, plaintext=text)


def prove(case, root, reference, radius, output, deadline, support=None, fixed_witness=False):
    started = awake()
    hidden = hidden_positions(case)
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        encoding = build(solver, case, root)
        formula = encoding.formula
        pure = formula.counts()
        add_distance(encoding, reference, radius)
        fixed_values = FixedValues(solver)
        natively = NativeCounts(fixed_values)
        phases = []
        if support is not None:
            # An opened safety control can test the already-known far witness
            # as a phase preference. Only syntax matters to the decision.
            for slot, glyph in enumerate(support["q"]):
                phases.append(encoding.names.forward[slot][glyph])
            for move, row in zip(encoding.moves, support["T"], strict=True):
                phases.extend(move.inverse[new][(old + 1) % case.n]
                              for new, old in enumerate(row))
            phases.extend(encoding.letters[encoding.paths[m][i+1]][support["plaintext"][m][i]]
                          for m, i in hidden)
            phases = list(dict.fromkeys(lit for lit in phases if lit > 1))
            if fixed_witness:
                for lit in phases:
                    solver.add_clause([lit])
            else:
                solver.set_phases(phases)
        fixed = dict(pure=pure, cnf=formula.counts(), families=formula.family_counts(),
                     topology=dict(encoding.topology), candidate_sha256=text_hash(reference),
                     hidden=len(hidden), radius=radius, phase_witness=support is not None and not fixed_witness,
                     fixed_safety_witness=fixed_witness, fixed_safety_literals=len(phases) if fixed_witness else 0)

        def save(status, **fields):
            write(output, dict(fixed, status=status, seconds=awake()-started,
                               native=natively.counts(), sat=solver.accum_stats(),
                               peak_rss_bytes=peak_rss(), **fields))

        save("RUNNING")
        while awake() < deadline:
            solver.conf_budget(2000)
            solver.dec_budget(max(12000, 2 * formula.variables))
            result = solver.solve_limited()
            if result is True:
                key = witness(encoding, ProjectedModel(fixed_values))
                delta = distance(hidden, reference, key["plaintext"])
                assert delta > radius
                save("SAT", distance=delta, far=key, far_sha256=text_hash(key["plaintext"]))
                return
            if result is False:
                save("UNSAT")
                return
        save("TIMEOUT")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prove", action="store_true", required=True)
    parser.add_argument("packet", type=Path)
    parser.add_argument("root", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("radius", type=int)
    parser.add_argument("output", type=Path)
    parser.add_argument("deadline", type=float)
    parser.add_argument("--safety-phase-witness", type=Path)
    parser.add_argument("--fix-safety-witness", action="store_true")
    args = parser.parse_args()
    assert args.radius >= 0 and (not args.fix_safety_witness or args.safety_phase_witness)
    support = load(args.safety_phase_witness) if args.safety_phase_witness else None
    prove(load_case(args.packet), load(args.root), load(args.reference), args.radius,
          args.output, args.deadline, support, args.fix_safety_witness)


if __name__ == "__main__":
    main()
