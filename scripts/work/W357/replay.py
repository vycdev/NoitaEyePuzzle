"""Check proof branches from raw steps with an independent elimination order."""

from collections import Counter, defaultdict
from types import SimpleNamespace

from commute_linear import checkpoint
from geometry import check_geometric, independent_wedges
from model import Step, check_witness


def rebuild(words, rows, prime):
    """Use explicit adjacent reads and occurrence lists, without Model's emit loop."""
    flat = [(p, t) for p, row in enumerate(rows) for t in range(len(row))]
    actions = tuple(dict.fromkeys(words[p][t] for p, t in flat))
    positions = {a: i for i, a in enumerate(actions)}
    observations = []
    occurrences = defaultdict(list)
    for i, (p, t) in enumerate(flat):
        action = words[p][t]
        prefix = sum(1 << positions[a] for a, count in Counter(words[p][:t]).items() if count % 2)
        observations.append(Step(p, t + 1, rows[p][t - 1] if t else prime, rows[p][t], action, prefix))
        occurrences[action].append(i)
    clauses = sorted(((indices[0], j) for indices in occurrences.values() for j in indices[1:]),
                     key=lambda pair: pair[1])
    return SimpleNamespace(words=words, rows=rows, prime=prime, cards=tuple(sorted(set().union(*rows))),
                           start=prime, steps=observations, clauses=clauses, actions=actions)


def independent_row(model, clause, negative):
    left, right = (model.steps[i] for i in model.clauses[clause])
    coefficient = -1 if negative else 1
    values = Counter({right.current: 1})
    values[right.previous] -= 1
    values[left.current] -= coefficient
    values[left.previous] += coefficient
    return values


def raw_parity(model, clause, negative):
    occurrences = Counter()
    for index in model.clauses[clause]:
        step = model.steps[index]
        occurrences.update(model.words[step.panel][:step.time - 1])
    return {a for a, number in occurrences.items() if number % 2}, negative


class Ascending:
    """Use glyph-first pivots and a separate last column for the constant."""

    def __init__(self, prime, pivots=None):
        self.prime = prime
        self.constant = prime + 1
        self.pivots = {} if pivots is None else pivots.copy()

    def reduce(self, original):
        prime = self.prime
        remainder = {col % (prime + 2): c % prime for col, c in original.items() if c % prime}
        for pivot, row in sorted(self.pivots.items()):
            factor = remainder.get(pivot, 0)
            if factor:
                for col, value in row.items():
                    new = (remainder.get(col, 0) - factor * value) % prime
                    if new:
                        remainder[col] = new
                    else:
                        remainder.pop(col, None)
        return remainder

    def insert(self, original):
        row = self.reduce(original)
        if row:
            pivot = min(row)
            factor = pow(row[pivot], -1, self.prime)
            self.pivots[pivot] = {c: v * factor % self.prime for c, v in row.items()}


def no_injection(model, system, deadline):
    """Independently enumerate field assignments, pruning only known equalities."""
    prime = model.prime
    assert system.constant not in system.pivots
    forms = [system.reduce({col: 1}) for col in model.cards]
    free = sorted(set().union(*forms) - {system.constant})
    forms.sort(key=lambda row: max((k for k in row if k != system.constant), default=-1))
    assignments = {system.constant: 1}
    calls = 0

    def visit(depth):
        nonlocal calls
        calls += 1
        if calls % 64 == 1:
            checkpoint(deadline)
        observed = set()
        for coefficients in forms:
            if any(k not in assignments for k in coefficients):
                break
            x = sum(c * assignments[k] for k, c in coefficients.items()) % prime
            if x in observed:
                return True
            observed.add(x)
        if depth == len(free):
            return False
        key = free[depth]
        for value in range(prime):
            assignments[key] = value
            if not visit(depth + 1):
                return False
        del assignments[key]
        return True

    assert visit(0), 'claimed finite exclusion has an injection'
    return calls


def check_proof(model, result, full, deadline=float('inf')):
    assert result['status'] == 'UNSAT'
    if 'geometry' in result:
        check_geometric(model, result['geometry'])
        return {'geometry_clauses': len(result['geometry'][1])}
    system = Ascending(model.prime)
    system.insert({model.cards[0]: 1})
    system.insert({model.cards[1]: 1, -1: -1})
    wedges = independent_wedges(model)
    for a, center, b in wedges:
        system.insert({a: 1, center: -2, b: 1})
    checks = Counter()

    def visit(node, equations, parity, selected):
        checkpoint(deadline)
        kind, *data = node
        checks[kind] += 1
        if kind == 'constant':
            assert not equations.reduce({-1: 1})
        elif kind == 'collision':
            a, b = data
            assert a != b and a in model.cards and b in model.cards
            assert not equations.reduce({a: 1, b: -1})
        elif kind == 'parity':
            assert None in parity and parity[None][1]
        elif kind == 'finite':
            checks['finite_replay_nodes'] += no_injection(model, equations, deadline)
        else:
            assert kind == 'split'
            clause, plus, minus = data
            assert 0 <= clause < len(model.clauses) and clause not in selected
            for negative, child in enumerate((plus, minus)):
                next_eq = Ascending(model.prime, equations.pivots)
                next_eq.insert(independent_row(model, clause, negative))
                next_parity = parity.copy()
                if full:
                    active, value = raw_parity(model, clause, negative)
                    while active:
                        pivot = min(active)
                        if pivot not in next_parity:
                            next_parity[pivot] = (active, value)
                            break
                        previous, rhs = next_parity[pivot]
                        active ^= previous
                        value ^= rhs
                    if not active and value:
                        next_parity[None] = (set(), value)
                visit(child, next_eq, next_parity, selected | {clause})

    visit(result['proof'], system, {}, set())
    return {'independent_midpoints': len(wedges), **checks}


def replay(model, result, full, deadline=float('inf')):
    if result['status'] == 'FEASIBLE':
        return check_witness(model.words, model.rows, model.prime, result['witness'], full)
    if result['status'] == 'UNSAT':
        return check_proof(model, result, full, deadline)
    assert result['status'] == 'UNKNOWN'
    return None
