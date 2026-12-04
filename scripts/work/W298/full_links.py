"""One-hot table for three-class carry with a single incompatible-link marker."""

from itertools import product

from cut_controls import interval_options
from fixtures import ANCHOR, LABELS, PHASES, prior

COLOR_WORDS = tuple(product(PHASES, repeat=3))


def assemble_links(tapes, labels=LABELS, anchor=ANCHOR):
    top = 0

    def allocate(count):
        nonlocal top
        first = top + 1
        top += count
        return tuple(range(first, top + 1))

    glyphs = {glyph: allocate(3) for glyph in labels}
    clauses = [(glyphs[anchor][0],)]
    for bits in glyphs.values():
        clauses.extend(prior.exact_signed(bits, 1))
    for color in PHASES:
        clauses.append(tuple(bits[color] for bits in glyphs.values()))

    panels = []
    for options in tapes:
        gates = allocate(len(options)) if len(options) > 1 else (None,)
        if len(gates) > 1:
            clauses.extend(prior.exact_signed(gates, 1))
        panel = []
        for (phase, tape), gate in zip(options, gates, strict=True):
            guard = () if gate is None else (-gate,)
            states = [allocate(3) for _ in range(len(tape) + 1)]
            for bits in states:
                clauses.extend(guard + rule for rule in prior.exact_signed(bits, 1))
            breaks = allocate(len(tape))
            if breaks:
                clauses.append(guard + (-breaks[0],))
                rules, top = prior.at_most(breaks[1:], 1, top)
                clauses.extend(rules)
            for i, triple in enumerate(tape):
                link_clauses(clauses, glyphs, guard, triple, states[i], states[i + 1], breaks[i])
            panel.append(prior.Panel(phase, gate, tape, breaks[1:]))
        panels.append(panel)
    return prior.Formula(list(dict.fromkeys(clauses)), top, glyphs, panels, 3, anchor)


def link_clauses(clauses, glyphs, guard, triple, before, after, marker):
    for colors in COLOR_WORDS:
        assignment = dict(zip(triple, colors, strict=True))
        if tuple(assignment[g] for g in triple) != colors:
            continue
        declaration = guard + tuple(-glyphs[g][color] for g, color in assignment.items())
        distinct = len(set(colors))
        if distinct == 1:
            clauses.append(declaration)
        elif distinct == 3:
            clauses.append(declaration + (-marker,))
            for color in PHASES:
                clauses.append(declaration + (-before[color], after[color]))
        else:
            doubled, = (c for c in PHASES if colors.count(c) == 2)
            missing, = (c for c in PHASES if c not in colors)
            clauses.extend((declaration + (after[missing],),
                            declaration + (marker, before[doubled]),
                            declaration + (-marker, -before[doubled])))


def witness(formula, model, tapes):
    selected = formula.witness(model)
    chart = dict(selected["chart"])
    for i, (options, phase) in enumerate(zip(tapes, selected["phases"], strict=True)):
        profiles = prior.class_events(dict(options)[phase], chart)
        cuts = interval_options(profiles, classes=3)
        if not cuts:
            raise ValueError("implicit full model could not reconstruct a legal physical cut")
        selected["cuts"][i] = cuts[0]
    return selected
