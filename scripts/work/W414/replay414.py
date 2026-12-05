"""Independent physical and modular certificate replay for masked reads."""

from collections import Counter, defaultdict
from itertools import product

from commute_linear import checkpoint, dense_rref


TOP = ('top',)


class ProofTrace:
    def __init__(self, words, rows, prime):
        self.prime = prime
        self.named = sorted({('glyph', g) for row in rows for g in row if g is not None})
        self.erased = []
        self.visits = defaultdict(list)
        self.previous, self.current, self.action, self.prefix = {}, {}, {}, {}
        for panel, (word, row) in enumerate(zip(words, rows)):
            previous = TOP
            for time, (action, glyph) in enumerate(zip(word, row), 1):
                cell = panel, time
                site = ('latent', *cell) if glyph is None else ('glyph', glyph)
                if glyph is None:
                    self.erased.append(site)
                self.previous[cell], self.current[cell], self.action[cell] = previous, site, action
                self.prefix[cell] = frozenset(a for a, n in Counter(word[:time - 1]).items() if n % 2)
                self.visits[action].append(cell)
                previous = site
        self.ties = sorted(((cells[0], later) for cells in self.visits.values() for later in cells[1:]),
                           key=lambda pair: pair[1])
        self.parity_sets = [self.prefix[a] ^ self.prefix[b] for a, b in self.ties]

    def signatures(self, basis):
        span = {frozenset(): frozenset()}
        for bit, tie in enumerate(basis):
            assert 0 <= tie < len(self.ties)
            row = self.parity_sets[tie]
            added = {known ^ row: choices | {bit} for known, choices in span.items()}
            assert span.keys().isdisjoint(added)
            span.update(added)
        return [span[row] for row in self.parity_sets]

    def occurrence(self, cell, sign):
        # d_a is measured at the action's first occurrence.
        row = Counter({self.current[cell]: 1})
        row[self.previous[cell]] -= 1
        row['action', self.action[cell]] -= sign
        return row

    def verify_collision(self, face, orientations):
        total, used = Counter(), set()
        for tie, multiplier in face['terms']:
            assert 0 <= tie < len(self.ties) and tie not in used
            assert 0 < multiplier < self.prime
            used.add(tie)
            first, later = self.ties[tie]
            sign = orientations[tie]
            for cell, ratio, orientation in ((later, 1, sign), (first, -sign, 1)):
                for key, coefficient in self.occurrence(cell, orientation).items():
                    total[key] += multiplier * ratio * coefficient
        first, second = (('glyph', g) for g in face['pair'])
        assert first != second and first in self.named and second in self.named
        assert {k: v % self.prime for k, v in total.items() if v % self.prime} == {
            first: 1, second: self.prime - 1}
        return len(used)

    def verify_finite(self, face, orientations, deadline, finite_limit):
        p = self.prime
        positions = [TOP, *self.erased, *self.named]
        index = {x: j for j, x in enumerate(positions)}
        constant = len(index)
        signs = {self.ties[k][1]: sign for k, sign in enumerate(orientations)}

        def form(cell):
            row = [0] * (constant + 1)
            row[index[self.current[cell]]] += signs.get(cell, 1)
            row[index[self.previous[cell]]] -= signs.get(cell, 1)
            return row

        equations = []
        for visits in self.visits.values():
            anchor = form(visits[-1])
            equations.extend([[(a - b) % p for a, b in zip(form(cell), anchor)] for cell in visits[:-1]])
        for k, g in enumerate(self.named[:2]):
            row = [0] * (constant + 1)
            row[index[g]], row[constant] = 1, (-k) % p
            equations.append(row)
        rref, pivots = dense_rref(equations, constant + 1, p)
        assert constant not in pivots
        free = sorted(set(range(constant)) - set(pivots))
        expressions = {j: {j: 1} for j in free}
        expressions.update({j: {k: -row[k] % p for k in (*free, constant) if row[k]}
                            for j, row in zip(pivots, rref)})
        named = [expressions[index[g]] for g in self.named]
        active = sorted(set().union(*named) - {constant})
        assert len(active) == face['free_dimension'] and p ** len(active) <= finite_limit
        for values in product(range(p), repeat=len(active)):
            checkpoint(deadline)
            parameters = {constant: 1, **dict(zip(active, values))}
            coords = [sum(parameters[k] * value for k, value in row.items()) % p for row in named]
            assert len(coords) != len(set(coords))
        return p ** len(active)


def verify_faces(trace, result, deadline, finite_limit=100_000):
    basis = result['basis_ties']
    assert len(basis) <= 12
    forms = trace.signatures(basis)
    expected = set(range(1 << len(basis)))
    covered = set()
    counters = Counter()
    for face in result['faces']:
        checkpoint(deadline)
        signature = face['signature']
        assert signature in expected and signature not in covered
        covered.add(signature)
        on = {bit for bit in range(len(basis)) if signature >> bit & 1}
        orientation = [(-1) ** (len(on & bits) % 2) for bits in forms]
        kind = face['kind']
        if kind == 'collision':
            counters['row_terms'] += trace.verify_collision(face, orientation)
        else:
            assert kind == 'finite'
            counters['finite_charts'] += trace.verify_finite(face, orientation, deadline, finite_limit)
        counters[kind] += 1
    if result['status'] == 'UNSAT':
        assert covered == expected and not result['unknown']
    elif result['status'] == 'SAT':
        sig = result['witness_signature']
        assert sig in expected - covered
        negatives = {int(a) for a, (s, _) in result['witness']['moves'].items() if s < 0}
        assert all((-1) ** (len(negatives & trace.parity_sets[tie]) % 2) == (-1) ** ((sig >> b) & 1)
                   for b, tie in enumerate(basis))
    else:
        assert result['status'] == 'UNKNOWN' and covered != expected
    return {'rank': len(basis), 'possible': len(expected), 'covered': len(covered), **counters}


def physical_replay(words, rows, prime, witness, predict=True):
    """Use explicit forward card movements and an independent reverse pullback."""
    coordinates = {int(g): x for g, x in witness['coordinates'].items()}
    named = {g for row in rows for g in row if g is not None}
    assert named <= set(coordinates)
    if predict:
        assert set(coordinates) == named
    assert len(set(coordinates.values())) == len(coordinates)
    assert all(0 <= g < prime and 0 <= x < prime for g, x in coordinates.items())
    top = witness['top']
    assert 0 <= top < prime
    moves = {int(a): (s, b) for a, (s, b) in witness['moves'].items()}
    assert moves.keys() == {a for w in words for a in w}
    assert all(s in (-1, 1) and 0 <= b < prime for s, b in moves.values())
    vacant = iter(sorted(set(range(prime)) - coordinates.keys()))
    occupied = {x: g for g, x in coordinates.items()}
    reset = tuple(occupied[x] if x in occupied else next(vacant) for x in range(prime))
    predictions = []
    reverse_visits, retained = 0, 0
    for panel, (word, row) in enumerate(zip(words, rows)):
        state = reset
        for time, (action, glyph) in enumerate(zip(word, row), 1):
            sign, offset = moves[action]
            destination = [None] * prime
            for old, card in enumerate(state):
                destination[sign * (old - offset) % prime] = card
            state = destination
            site = top
            for previous_action in reversed(word[:time]):
                s, b = moves[previous_action]
                site = (s * site + b) % prime
                reverse_visits += 1
            observed = state[top]
            assert reset[site] == observed
            if glyph is None:
                predictions.append([panel, time, observed])
            else:
                assert observed == glyph
                retained += 1
    if predict:
        assert witness['predictions'] == predictions
    return {'retained_reads': retained, 'latent_predictions': predictions, 'reverse_visits': reverse_visits}
