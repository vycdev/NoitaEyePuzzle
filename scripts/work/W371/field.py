"""Propose charts by sharing provisional phases across equal prefix masks."""

from collections import defaultdict
from itertools import combinations
from time import process_time

from commute_linear import BudgetReached, Echelon, add_scaled, checkpoint, evaluate, find_injective
from geometry import build_geometry, consequences, wedge_row
from solve import parity_add, parity_residual, parity_value


def grouped_chart(model, deadline, max_nodes=20000):
    """Return a raw-model candidate or no proposal. A miss cannot refute unsigned feasibility."""
    groups = defaultdict(list)
    modulus = model.prime
    for i, (left, right) in enumerate(model.clauses):
        mask = model.steps[left].prefix ^ model.steps[right].prefix
        groups[mask].append(i)
    groups = sorted(groups.items(), key=lambda row: (-len(row[1]), row[1][0]))
    choices = [(mask, tuple(tuple(model.branch(i, sign)[0] for i in indices) for sign in (0, 1)))
               for mask, indices in groups]
    base = Echelon(modulus)
    base.insert({model.cards[0]: 1})
    base.insert({model.cards[1]: 1, -1: modulus - 1})
    geometry, wedges = consequences(model, build_geometry(model))
    stats = {'groups': len(groups), 'largest_group': max((len(t) for _, t in groups), default=0),
             'nodes': 0, 'finite_nodes': 0, 'seconds': 0}
    started = process_time()

    def extend(system, equations):
        new = Echelon(modulus)
        new.pivots = system.pivots.copy()
        for row in equations:
            reduced, _ = new.reduce(row.copy())
            if set(reduced) == {-1}:
                return None
            new.insert(reduced)
        unique = set()
        for card in model.cards:
            form, _ = new.reduce({card: 1})
            signature = tuple(sorted(form.items()))
            if signature in unique:
                return None
            unique.add(signature)
        return new

    def visit(system, remaining):
        stats['nodes'] += 1
        if stats['nodes'] > max_nodes:
            raise BudgetReached
        checkpoint(deadline)
        if not remaining:
            order = (model.start, *model.cards)
            free = sorted(set(order) - set(system.pivots))
            maps = [system.reduce({card: 1})[0] for card in order]
            forms = [[form.get(var, 0) for var in (-1, *free)] for form in maps]
            values, nodes = find_injective(forms, modulus, deadline)
            stats['finite_nodes'] += nodes
            return None if values is None else dict(zip(order, evaluate(forms, values, modulus)))

        both = None
        for index, (mask, equations) in enumerate(remaining):
            allowed = (0,) if mask == 0 else (0, 1)
            variants = [candidate for sign in allowed
                        if (candidate := extend(system, equations[sign])) is not None]
            if not variants:
                return None
            if len(variants) == 1:
                return visit(variants[0], remaining[:index] + remaining[index + 1:])
            if both is None:
                both = variants
        for candidate in both:
            chart = visit(candidate, remaining[1:])
            if chart is not None:
                return chart
        return None

    proposed = None
    if geometry is None:
        base = extend(base, (wedge_row(w, modulus) for w in wedges))
        if base is not None:
            try:
                proposed = visit(base, choices)
            except BudgetReached:
                stats['cap'] = True
    stats['seconds'] = process_time() - started
    return (None if proposed is None else model.witness(proposed)), stats


def complete_fixed(model, witness):
    """Complete signs at this chart only by binary elimination."""
    chart = {**witness['coordinates'], model.start: witness['start']}
    basis = {}
    prime = model.prime
    for i, (left, right) in enumerate(model.clauses):
        a, b = model.steps[left], model.steps[right]
        d1 = (chart[a.current] - chart[a.previous]) % prime
        d2 = (chart[b.current] - chart[b.previous]) % prime
        if d1 == d2 == 0:
            continue
        assert d2 in (d1, -d1 % prime)
        mask, rhs = parity_residual(a.prefix ^ b.prefix, int(d2 != d1), basis)
        if mask:
            basis = parity_add(mask, rhs, basis)
        elif rhs:
            return None
    return model.witness(chart, parity_value(basis))
