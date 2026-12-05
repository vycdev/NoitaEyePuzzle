"""W371 prefix parities with a separate site variable for each latent read."""

from collections import defaultdict
from time import process_time

from model import Step
from commute_linear import BudgetReached, Echelon, add_scaled, checkpoint, find_injective
from projected import parity, projection


RANK_LIMIT = 12
FINITE_LIMIT = 100_000


class MaskedModel:
    def __init__(self, words, rows, prime):
        assert len(words) == len(rows) and all(len(w) == len(r) for w, r in zip(words, rows))
        self.words, self.rows, self.prime = words, rows, prime
        self.start = prime
        self.cards = tuple(sorted({card for row in rows for card in row if card is not None}))
        assert all(0 <= card < prime for card in self.cards)
        self.actions = tuple(dict.fromkeys(action for word in words for action in word))
        indices = {action: i for i, action in enumerate(self.actions)}
        self.steps, self.clauses, self.first, self.erased = [], [], {}, {}
        next_site = prime + 1
        for panel, (word, row) in enumerate(zip(words, rows)):
            previous, prefix = self.start, 0
            for time, (action, card) in enumerate(zip(word, row), 1):
                if card is None:
                    self.erased[panel, time] = card = next_site
                    next_site += 1
                index = len(self.steps)
                self.steps.append(Step(panel, time, previous, card, action, prefix))
                first = self.first.setdefault(action, index)
                if index != first:
                    self.clauses.append((first, index))
                prefix ^= 1 << indices[action]
                previous = card
        self.variables = (*self.cards, self.start, *self.erased.values())

    def row(self, tie, reflected):
        a, b = (self.steps[i] for i in self.clauses[tie])
        scale = 1 if reflected else -1
        result = {}
        for site, coef in ((b.current, 1), (b.previous, -1),
                           (a.current, scale), (a.previous, -scale)):
            add_scaled(result, {site: 1}, coef, self.prime)
        return result

    def witness(self, chart, basis, signature):
        """Lift the quotient bits to action signs and complete the physical deck."""
        pivots = {}
        for bit, tie in enumerate(basis):
            a, b = (self.steps[i] for i in self.clauses[tie])
            row, rhs = a.prefix ^ b.prefix, (signature >> bit) & 1
            while row.bit_length() in pivots:
                previous, value = pivots[row.bit_length()]
                row ^= previous
                rhs ^= value
            assert row
            pivots[row.bit_length()] = row, rhs
        negative = 0
        for lead, (row, rhs) in sorted(pivots.items()):
            negative |= (rhs ^ parity(row & negative)) << (lead - 1)
        top = chart[self.start]
        moves = {}
        for bit, (action, index) in enumerate(self.first.items()):
            step = self.steps[index]
            orient = (-1) ** parity(step.prefix & negative)
            sign = (-1) ** ((negative >> bit) & 1)
            shift = orient * (chart[step.current] - chart[step.previous]) - (sign - 1) * top
            moves[action] = [sign, shift % self.prime]
        coordinates = {card: chart[card] for card in self.cards}
        missing = iter(sorted(set(range(self.prime)) - set(coordinates)))
        deck = [None] * self.prime
        for card, site in coordinates.items():
            deck[site] = card
        for site, card in enumerate(deck):
            if card is None:
                deck[site] = next(missing)
        return {'coordinates': coordinates, 'top': top, 'moves': moves,
                'predictions': [[p, t, deck[chart[var]]] for (p, t), var in self.erased.items()]}


def erase(rows, coordinates):
    return tuple(tuple(None if (p, t) in coordinates else g for t, g in enumerate(row, 1))
                 for p, row in enumerate(rows))


def linear_face(model, alternatives, forms, signature):
    p = model.prime
    system = Echelon(p)
    for i, form in enumerate(forms):
        system.insert(alternatives[i][parity(form & signature)].copy(), i)
    return system


def collision_rows(model, system):
    """One original-row certificate per repeated coordinate form."""
    groups = defaultdict(list)
    for card in model.cards:
        reduced, _ = system.reduce({card: 1})
        groups[tuple(sorted(reduced.items()))].append(card)
    for group in groups.values():
        for card in group[1:]:
            pair = group[0], card
            zero, terms = system.reduce({pair[0]: 1, pair[1]: model.prime - 1})
            assert not zero and terms
            yield {'kind': 'collision', 'pair': pair, 'terms': sorted(terms.items())}


def complete_face(model, system, deadline):
    p = model.prime
    if model.cards:
        system.insert({model.cards[0]: 1})
    if len(model.cards) > 1:
        system.insert({model.cards[1]: 1, -1: p - 1})
    expressions = {var: system.reduce({var: 1})[0] for var in model.variables}
    free = sorted(set().union(*(expressions[card] for card in model.cards)) - {-1})
    rows = [tuple(expressions[card].get(var, 0) for var in (-1, *free)) for card in model.cards]
    # W333's first row is a top coordinate and is exempt from injectivity.
    values, nodes = find_injective([(0,) * (1 + len(free)), *rows], p, deadline)
    if values is None:
        return None, nodes, len(free)
    assignment = {-1: 1, **dict(zip(free, values))}
    chart = {var: sum(coef * assignment.get(col, 0) for col, coef in row.items()) % p
             for var, row in expressions.items()}
    return chart, nodes, len(free)


def quotient(model):
    basis, forms = projection(model)
    alternatives = [[model.row(i, s) for s in (0, 1)] for i in range(len(forms))]
    return basis, forms, alternatives


def solve(model, deadline, limit_per_face=20):
    """Return a complete physical witness, a full signature cover, or UNKNOWN."""
    basis, forms, alternatives = quotient(model)
    rank = len(basis)
    result = {'status': 'UNKNOWN', 'basis_ties': basis, 'faces': [], 'unknown': [], 'nodes': 0}
    if rank > RANK_LIMIT:
        return {**result, 'reason': 'rank cap'}
    try:
        for signature in range(1 << rank):
            checkpoint(deadline)
            field = linear_face(model, alternatives, forms, signature)
            collision = next(collision_rows(model, field), None)
            if collision:
                result['faces'].append({'signature': signature, **collision})
                continue
            try:
                chart, nodes, dimension = complete_face(model, field, min(deadline, process_time() + limit_per_face))
            except BudgetReached:
                result['unknown'].append(signature)
                continue
            result['nodes'] += nodes
            if chart is not None:
                return {**result, 'status': 'SAT', 'witness_signature': signature,
                        'witness': model.witness(chart, basis, signature)}
            if model.prime ** dimension <= FINITE_LIMIT:
                result['faces'].append({'signature': signature, 'kind': 'finite', 'free_dimension': dimension})
            else:
                result['unknown'].append(signature)
    except BudgetReached:
        return {**result, 'reason': 'CPU cap'}
    if not result['unknown']:
        result['status'] = 'UNSAT'
    return result
