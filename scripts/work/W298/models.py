"""Construct both branch menus and decode their projected models."""

from itertools import product

from fixtures import ANCHOR, E2, LABELS, PHASES, W1, prior, split, w252
from cut_controls import interval_options
from sign import assemble_sign


def projection(tapes, method, labels=LABELS, anchor=ANCHOR):
    if method == "baseline":
        base = prior.assemble(tapes, labels, anchor=anchor)
        strength = w252.build(tapes, labels, anchor, kind="carry")
        if base.size != strength.top:
            raise ValueError("baseline changed carry variables")
        base.clauses = strength.clauses
        return base

    formula = assemble_sign(tapes, labels, anchor=anchor)
    variables = {g: bits[0] for g, bits in formula.glyphs.items()}
    for panel in formula.panels:
        for tape in panel:
            guard = () if tape.gate is None else (-tape.gate,)
            for first in range(len(tape.tape)):
                for width in (2, 3):
                    end = first + width
                    if end > len(tape.tape):
                        continue
                    markers = tape.cuts[first:end - 1]
                    for sign in (-1, 1):
                        for support in w252.short_supports(tape.tape[first:end], variables, sign):
                            formula.clauses.append(guard + tuple(sorted(-lit for lit in support)) + markers)
    formula.clauses = list(dict.fromkeys(formula.clauses))
    return formula


def branch_menu(method):
    if method == "baseline":
        return split.BRANCHES
    return tuple(product(PHASES, repeat=2))


def branch_name(branch):
    return branch.name if isinstance(branch, split.Branch) else f"w1p{branch[0]}_e2p{branch[1]}"


def phase_lit(formula, index, phase):
    tape, = (tape for tape in formula.panels[index] if tape.phase == phase)
    return [] if tape.gate is None else [(tape.gate,)]


def branch_rules(formula, method, branch):
    if method == "baseline":
        return split.branch_clauses(formula.panels[W1], branch)
    return phase_lit(formula, W1, branch[0]) + phase_lit(formula, E2, branch[1])


def scope(witness, tapes, method, branch):
    if method == "baseline":
        split.require_branch(witness, branch, tapes)
    elif (witness["phases"][W1], witness["phases"][E2]) != branch:
        raise ValueError("witness selected a phase outside the two-phase branch")


def projection_witness(formula, model, method, branch, tapes):
    witness = formula.witness(model)
    if method == "two_phase":
        chart = dict(witness["chart"])
        for i, (options, phase) in enumerate(zip(tapes, witness["phases"], strict=True)):
            triples = dict(options)[phase]
            counts = [sum(chart[g] == 0 for g in triple) for triple in triples]
            options = interval_options(counts, 1)
            if not options:
                raise ValueError("sign projection had no legal physical cut")
            witness["cuts"][i] = options[0]
    scope(witness, tapes, method, branch)
    return witness


def lift_assumptions(formula, witness, use_membership):
    phases = [tape.gate for panel, phase in zip(formula.panels, witness["phases"], strict=True)
              for tape in panel if tape.phase == phase and tape.gate is not None]
    if use_membership:
        phases.extend(formula.glyphs[g][0] if c == 0 else -formula.glyphs[g][0]
                      for g, c in witness["chart"])
    return phases
