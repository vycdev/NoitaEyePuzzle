"""Necessary binary carries with a shared framing and reset for a fixed membership."""

from itertools import pairwise, product

from packets316 import ANCHOR, LABELS, PHASES, prior


def class_zero_cuts(counts):
    """Return the allowed physical resets, where None means continuous carry."""
    if 3 in counts:
        return ()
    events = [(i, count) for i, count in enumerate(counts) if count != 1]
    breaks = [(i + 1, j) for (i, a), (j, b) in pairwise(events) if a == b]
    if not breaks:
        return (None, *range(1, len(counts)))
    if len(breaks) != 1:
        return ()
    lo, hi = breaks[0]
    return tuple(range(lo, hi + 1))


def scope(tapes, pair):
    return [tuple((phase, tape) for phase, tape in options
                  if i not in (1, 2) or phase == pair[i - 1])
            for i, options in enumerate(tapes)]


def build(tapes, members, labels=LABELS, anchor=ANCHOR):
    """All three binary carries, using one split of the complement and common cuts.

    This drops the one-hot constraint on the three carry bits. At an interior
    cut, both complementary bits may start again, but at the same boundary.
    """
    top = 0

    def allocate(n):
        nonlocal top
        first = top + 1
        top += n
        return tuple(range(first, top + 1))

    # The first bit is fixed by the supplied class-0 chart. Complementary
    # glyphs need just one Boolean to choose between classes 1 and 2.
    flags = allocate(len(labels))
    split = dict(zip((g for g in labels if g not in members), allocate(len(labels) - len(members)), strict=True))
    glyphs = {}
    clauses = []
    for glyph, flag in zip(labels, flags, strict=True):
        if glyph in members:
            dummy, = allocate(1)
            glyphs[glyph] = (flag, dummy, dummy)
            clauses.extend(((flag,), (-dummy,)))
        else:
            glyphs[glyph] = (flag, split[glyph], -split[glyph])
            clauses.append((-flag,))
    clauses.append((glyphs[anchor][0],))
    for color in (1, 2):
        clauses.append(tuple(glyphs[g][color] for g in split))

    panels = []
    for options in tapes:
        legal = []
        for phase, tape in options:
            cuts = class_zero_cuts([sum(g in members for g in triple) for triple in tape])
            if cuts:
                legal.append((phase, tape, cuts))
        if not legal:
            clauses.append(())
        gates = allocate(len(legal)) if len(legal) != 1 else (None,)
        if len(legal) > 1:
            clauses.extend(prior.exact_signed(gates, 1))
        panel = []
        for (phase, tape, domain), gate in zip(legal, gates, strict=True):
            guard = () if gate is None else (-gate,)
            cuts = allocate(max(0, len(tape) - 1))
            budget, top = prior.at_most(cuts, 1, top)
            clauses.extend(budget)
            if None not in domain:
                clauses.append(guard + tuple(cuts[cut - 1] for cut in domain))
            left = allocate(2)
            for index, triple in enumerate(tape):
                right = allocate(2)
                marker = () if index == 0 else (cuts[index - 1],)
                complement = [g for g in triple if g not in members]
                distinct = tuple(dict.fromkeys(complement))
                for assignment in product((False, True), repeat=len(distinct)):
                    choice = dict(zip(distinct, assignment, strict=True))
                    n1 = sum(choice[g] for g in complement)
                    declaration = guard + tuple(-split[g] if choice[g] else split[g] for g in distinct)
                    for color, count in enumerate((n1, len(complement) - n1)):
                        if count == 3:
                            clauses.append(declaration)
                        elif count == 0:
                            clauses.extend((declaration + (right[color],),
                                            declaration + marker + (-left[color],)))
                        elif count == 2:
                            clauses.extend((declaration + (-right[color],),
                                            declaration + marker + (left[color],)))
                        else:
                            clauses.extend((declaration + marker + (-left[color], right[color]),
                                            declaration + marker + (left[color], -right[color])))
                left = right
            panel.append(prior.Panel(phase, gate, tape, cuts))
        panels.append(panel)
    return prior.Formula(list(dict.fromkeys(clauses)), top, glyphs, panels, 3, anchor)


def decode(formula, model):
    """Read signed glyph literals and the selected shared phase/cut on each panel."""
    chosen = set(model)
    chart = [(g, next(c for c, bit in enumerate(bits) if bit in chosen)) for g, bits in formula.glyphs.items()]
    phases, cuts = [], []
    for options in formula.panels:
        panel, = (p for p in options if p.gate is None or p.gate in chosen)
        phases.append(panel.phase)
        cuts.append(next((i for i, m in enumerate(panel.cuts, 1) if m in chosen), None))
    return {"chart": chart, "phases": phases, "cuts": cuts}

