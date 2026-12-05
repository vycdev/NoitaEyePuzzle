"""Fixed-membership completion with a common two-bit one-hot carry state."""

from itertools import product

from cohort import prior
from coupled import class_zero_cuts
from packets316 import ANCHOR, LABELS


def build(tapes, members, labels=LABELS, anchor=ANCHOR):
    nvars = 0

    def allocate(n):
        nonlocal nvars
        first = nvars + 1
        nvars += n
        return tuple(range(first, nvars + 1))

    yes, = allocate(1)
    complement = [g for g in labels if g not in members]
    choices = dict(zip(complement, allocate(len(complement)), strict=True))
    glyphs = {g: (yes, -yes, -yes) if g in members else (-yes, choices[g], -choices[g]) for g in labels}
    clauses = [(yes,), (glyphs[anchor][0],), tuple(choices.values()), tuple(-v for v in choices.values())]
    panels = []
    for options in tapes:
        legal = []
        for phase, tape in options:
            domain = class_zero_cuts([sum(g in members for g in triple) for triple in tape])
            if domain:
                legal.append((phase, tape, domain))
        if not legal:
            clauses.append(())
        gates = allocate(len(legal)) if len(legal) != 1 else (None,)
        if len(legal) > 1:
            clauses.extend(prior.exact_signed(gates, 1))
        panel = []
        for (phase, tape, domain), gate in zip(legal, gates, strict=True):
            guard = () if gate is None else (-gate,)
            cuts = allocate(max(0, len(tape) - 1))
            limit, nvars = prior.at_most(cuts, 1, nvars)
            clauses.extend(limit)
            if None not in domain:
                clauses.append(guard + tuple(cuts[cut - 1] for cut in domain))
            left = allocate(2)
            clauses.append(guard + (-left[0], -left[1]))
            for i, t in enumerate(tape):
                right = allocate(2)
                clauses.append(guard + (-right[0], -right[1]))
                no_reset = () if i == 0 else (cuts[i - 1],)
                active = [g for g in t if g in choices]
                unique = tuple(dict.fromkeys(active))
                for assign in product((False, True), repeat=len(unique)):
                    color1 = dict(zip(unique, assign, strict=True))
                    declared = guard + tuple(-choices[g] if color1[g] else choices[g] for g in unique)
                    before = declared + no_reset
                    n1 = sum(color1[g] for g in active)
                    counts = (3 - len(active), n1, len(active) - n1)
                    if 3 in counts:
                        clauses.append(declared)
                    elif counts == (1, 1, 1):
                        for a, b in zip(left, right, strict=True):
                            clauses.extend((before + (-a, b), before + (a, -b)))
                    else:
                        for prefix, states, color in ((before, left, counts.index(2)),
                                                      (declared, right, counts.index(0))):
                            if color == 0:
                                clauses.extend(prefix + (-bit,) for bit in states)
                            else:
                                clauses.append(prefix + (states[color - 1],))
                left = right
            panel.append(prior.Panel(phase, gate, tape, cuts))
        panels.append(panel)
    return prior.Formula(list(dict.fromkeys(clauses)), nvars, glyphs, panels, 3, anchor)
