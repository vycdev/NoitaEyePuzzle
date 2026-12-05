"""Finite sign branching with exact linear constraints and explicit proof trees."""

from collections import Counter
from itertools import combinations
from time import process_time

from commute_linear import BudgetReached, Echelon, add_scaled, checkpoint, evaluate, find_injective
from geometry import build_geometry, consequences, wedge_row


def normalized(row, prime):
    if not row:
        return ()
    scale = pow(row[max(row)], -1, prime)
    return tuple(sorted((c, scale * v % prime) for c, v in row.items()))


def parity_residual(mask, value, basis):
    for pivot, (row, rhs) in basis.items():
        if mask & pivot:
            mask ^= row
            value ^= rhs
    return mask, value


def parity_add(mask, value, basis):
    assert mask
    new = 1 << (mask.bit_length() - 1)
    return dict(sorted({**basis, new: (mask, value)}.items(), reverse=True))


def parity_value(basis):
    answer = 0
    for pivot, (mask, rhs) in reversed(tuple(basis.items())):
        if (bin(mask & answer).count('1') % 2) != rhs:
            answer |= pivot
    return answer


def row_in_forms(row, forms, prime):
    result = {}
    for col, value in row.items():
        add_scaled(result, forms[col], value, prime)
    return result


def as_forms(system, variables):
    return {col: system.reduce({col: 1})[0] for col in variables}


def residual_pairs(forms, cards, prime):
    pairs = {}
    for a, b in combinations(cards, 2):
        difference = forms[a].copy()
        add_scaled(difference, forms[b], -1, prime)
        if not difference:
            return {}, (a, b)
        if len(difference) > 1 or -1 not in difference:
            pairs.setdefault(normalized(difference, prime), (a, b))
    return pairs, None


def search(model, full, deadline=float('inf')):
    prime = model.prime
    groups = build_geometry(model)
    geometric, wedges = consequences(model, groups)
    stats = {'geometric_components': len(groups), 'midpoints': len(wedges), 'nodes': 0,
             'splits': 0, 'units': 0, 'comparison_rows': 0, 'finite_nodes': 0}
    if geometric:
        return {'status': 'UNSAT', 'geometry': geometric, 'stats': stats}
    base = Echelon(prime)
    base.insert({model.cards[0]: 1})
    base.insert({model.cards[1]: 1, -1: prime - 1})
    for wedge in wedges:
        reduced, _ = base.reduce(wedge_row(wedge, prime))
        if set(reduced) == {-1}:
            return {'status': 'UNSAT', 'proof': ['constant'], 'stats': stats}
        base.insert(reduced)
    clauses = [tuple(model.branch(i, b) for b in (0, 1)) for i in range(len(model.clauses))]
    coverage = Counter(c for sides in clauses for row, _ in sides for c in row)
    variables = (-1, *model.cards, model.start)

    def visit(system, parity, active):
        stats['nodes'] += 1
        checkpoint(deadline)
        forms = as_forms(system, variables)
        # Equal pairs are also used to rule out signs that would force a collision.
        keys, forced = residual_pairs(forms, model.cards, prime)
        if forced:
            return None, ['collision', *forced]
        unresolved, selected, priority = [], None, None
        for index in active:
            flags, losses = [], []
            for choice, (row, mask) in enumerate(clauses[index]):
                residual = row_in_forms(row, forms, prime)
                reduced_mask, value = parity_residual(mask, choice, parity) if full else (0, 0)
                stats['comparison_rows'] += 1
                collision = keys.get(normalized(residual, prime)) if residual else None
                if not reduced_mask and value:
                    losses.append(['parity'])
                elif set(residual) == {-1}:
                    losses.append(['constant'])
                elif collision:
                    losses.append(['collision', *collision])
                else:
                    losses.append(None)
                flags.append((residual, reduced_mask, value))
            if full and not flags[0][0] and not flags[1][0]:
                # Either parity choice satisfies the raw clause in this quotient.
                continue
            if any(not residual and not mask and loss is None
                   for (residual, mask, _), loss in zip(flags, losses)):
                continue
            bad = sum(loss is not None for loss in losses)
            if bad == 2:
                return None, ['split', index, *losses]
            unresolved.append(index)
            rank = (-bad, sum(len(row) for row, _, _ in flags),
                    -sum(coverage[col] for row, _, _ in flags for col in row), index)
            if priority is None or rank < priority:
                selected, priority = (index, flags, losses), rank
        if selected is None:
            free = sorted(set(variables) - {-1} - set(system.pivots))
            order = (model.start, *model.cards)
            finish = [[forms[c].get(k, 0) for k in (-1, *free)] for c in order]
            assignment, nodes = find_injective(finish, prime, deadline)
            stats['finite_nodes'] += nodes
            if assignment is None:
                return None, ['finite']
            chart = dict(zip(order, evaluate(finish, assignment, prime)))
            return model.witness(chart, parity_value(parity) if full else None), None
        index, flags, losses = selected
        unresolved.remove(index)
        stats['splits'] += 1
        stats['units'] += any(losses)
        for choice, ((residual, mask, rhs), loss) in enumerate(zip(flags, losses)):
            if loss is not None:
                continue
            other = Echelon(prime)
            other.pivots = system.pivots.copy()
            other.insert(residual)
            signs = parity_add(mask, rhs, parity) if mask else parity
            witness, proof = visit(other, signs, unresolved)
            if witness is not None:
                return witness, None
            losses[choice] = proof
        return None, ['split', index, *losses]

    try:
        witness, proof = visit(base, {}, range(len(clauses)))
    except BudgetReached:
        return {'status': 'UNKNOWN', 'stats': stats}
    if witness is not None:
        return {'status': 'FEASIBLE', 'witness': witness, 'stats': stats}
    return {'status': 'UNSAT', 'proof': proof, 'stats': stats}
