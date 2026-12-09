"""Rebuild literal prefixes and replay physical cards independently."""

from collections import Counter, defaultdict
from itertools import product

from commute_linear import checkpoint, dense_rref


def physical(words, resets, moves, prime):
    """Move each card, then independently trace each read backwards to its reset."""
    outputs = []
    reverse_visits = 0
    for word, reset in zip(words, resets):
        state = reset[:]
        assert sorted(state) == list(range(prime))
        observed = []
        for t, action in enumerate(word, 1):
            s, b = moves[action]
            assert s in (1, -1) and 0 <= b < prime
            moved = [None] * prime
            for site, glyph in enumerate(state):
                moved[(s * site + b) % prime] = glyph
            assert moved[0] is not None
            state = moved
            read = 0
            for earlier in reversed(word[:t]):
                sign, offset = moves[earlier]
                read = (sign * (read - offset)) % prime
            assert state[0] == reset[read]
            observed.append(state[0])
            reverse_visits += t
        outputs.append(tuple(observed))
    return tuple(outputs), reverse_visits


def chart_resets(coordinates, reset_bits, panels, prime):
    assert set(coordinates) == set(range(prime))
    assert set(coordinates.values()) == set(range(prime))
    assert 0 <= reset_bits < 1 << (panels - 1)
    bits = (0, *((reset_bits >> k) & 1 for k in range(panels - 1)))
    forward = [[None] * prime for _ in bits]
    for orientation, deck in zip(bits, forward):
        for glyph, site in coordinates.items():
            deck[(-site if orientation else site) % prime] = glyph
    return forward


def check_witness(trace, words, rows, prime, witness, check_face=True):
    coordinates = {int(g): site for g, site in witness['coordinates'].items()}
    moves = {int(a): move for a, move in witness['moves'].items()}
    assert set(moves) == set().union(*words)
    if check_face:
        negatives = {a for a, (s, _) in moves.items() if s < 0}
        assert trace.signature(negatives) == witness['signature']
    resets = chart_resets(coordinates, witness['reset'], len(words), prime)
    outputs, visits = physical(words, resets, moves, prime)
    masked = []
    for p, line in enumerate(rows):
        for t, glyph in enumerate(line, 1):
            if glyph is None:
                masked.append([p, t, outputs[p][t - 1]])
            else:
                assert glyph == outputs[p][t - 1]
    assert masked == witness['predictions']
    return {'retained': sum(map(len, rows)) - len(masked), 'predictions': len(masked),
            'reverse_visits': visits}


def add(total, row, scale):
    for k, v in row.items():
        total[k] += scale * v


def nonzero(row, modulus=None):
    if modulus is None:
        return {k: v for k, v in row.items() if v}
    return {k: v % modulus for k, v in row.items() if v % modulus}


class LiteralTrace:
    def __init__(self, words, rows, prime, basis, shape=None):
        self.words, self.rows, self.prime, self.basis = words, rows, prime, basis
        self.current, self.prefix = {}, {}
        self.names, self.visits = set(), defaultdict(list)
        for p, word in enumerate(words):
            self.prefix[p, 0] = frozenset()
            for t, (a, glyph) in enumerate(zip(word, rows[p]), 1):
                cell = (p, t)
                self.prefix[cell] = frozenset(a for a, n in Counter(word[:t]).items() if n % 2)
                self.current[cell] = ('name', glyph) if glyph is not None else ('anonymous', p, t)
                if glyph is not None:
                    self.names.add(glyph)
                self.visits[a].append(cell)
        self.ties = sorted(((points[0], cell) for points in self.visits.values() for cell in points[1:]),
                           key=lambda pair: pair[1])
        self.raw = [self.prefix[a[0], a[1] - 1] ^ self.prefix[b[0], b[1] - 1] for a, b in self.ties]
        span = {frozenset(): frozenset()}
        for k, tie in enumerate(basis):
            assert 0 <= tie < len(self.ties)
            row = self.raw[tie]
            derived = {subset ^ row: selectors | {k} for subset, selectors in span.items()}
            assert span.keys().isdisjoint(derived)
            span.update(derived)
        self.forms = [span[row] for row in self.raw]
        self.run_forms, self.columns = [], []
        if shape is None:
            return
        for (p, t, q, u, size), ids, pairs in zip(shape[0], shape[2], shape[3]):
            assert words[p][t:t + size] == words[q][u:u + size]
            assert len(ids) == size + bool(t and u)
            raw = set()
            for c, (a, b) in zip(ids, pairs):
                assert tuple(sorted((a, b))) == shape[1][c]
                offset = a[1] - t
                assert offset == b[1] - u and 0 <= offset <= size
                assert (a[0], b[0]) == (p, q)
                assert words[p][t:a[1]] == words[q][u:b[1]]
                raw.add(self.prefix[a] ^ self.prefix[b])
            assert len(raw) == 1
            self.run_forms.append((span[raw.pop()], p, q))
            self.columns.append(dict(zip(ids, pairs)))

    def signature(self, negatives):
        return sum(1 << k for k, row in enumerate(self.basis) if len(self.raw[row] & negatives) % 2)

    def action_signs(self, signature):
        """Choose a lift using minimum action as pivot, independent of production order."""
        pivots = {}
        for k, tie in enumerate(self.basis):
            row, value = self.raw[tie], (signature >> k) & 1
            while row and min(row) in pivots:
                earlier, rhs = pivots[min(row)]
                row ^= earlier
                value ^= rhs
            assert row
            pivots[min(row)] = row, value
        negatives = set()
        for pivot, (row, value) in sorted(pivots.items(), reverse=True):
            if (value + len(row & negatives)) % 2:
                negatives.add(pivot)
        assert self.signature(negatives) == signature
        return negatives

    @staticmethod
    def selected(bits):
        return {i for i in range(bits.bit_length()) if bits & (1 << i)}

    @staticmethod
    def reset(p, negative_panels):
        return -1 if p in negative_panels else 1

    def runs_at(self, signature, reset):
        bits = self.selected(signature)
        reverse = {i + 1 for i in self.selected(reset)}
        return [(-1) ** (len(form & bits) + (p in reverse) + (q in reverse))
                for form, p, q in self.run_forms]

    def ties_at(self, signature, reset):
        bits = self.selected(signature)
        reverse = {i + 1 for i in self.selected(reset)}
        return [(-1) ** (len(form & bits) + (a[0] in reverse) + (b[0] in reverse))
                for form, (a, b) in zip(self.forms, self.ties)]

    def literal_equation(self, cell, negatives, reverse):
        # If F_t is the composition of forward moves, x = s_panel F_t^{-1}(0).
        # The coefficient of forward offset b_k in that inverse is -a_1 ... a_k.
        p, t = cell
        row = Counter()
        if t:
            row[self.current[cell]] = 1
        orientation = self.reset(p, reverse)
        for action in self.words[p][:t]:
            if action in negatives:
                orientation = -orientation
            row['forward_offset', action] += orientation
        return row

    def literal_tie(self, tie, ratio, negatives, reverse):
        a, b = self.ties[tie]
        row = Counter()
        for (p, t), factor in ((b, 1), (a, -ratio)):
            add(row, self.literal_equation((p, t), negatives, reverse), factor)
            add(row, self.literal_equation((p, t - 1), negatives, reverse), -factor)
        row = nonzero(row, self.prime)
        assert all(key[0] != 'forward_offset' for key in row)
        return row

    def column(self, r, c):
        a, b = self.columns[r][c]
        x, y = self.current[a], self.current[b]
        assert x[0] == y[0] == 'name'
        return (a, b), (x[1], y[1])

    def check_run(self, r, sign, failure, columns):
        assert sign in (1, -1) and len(set(columns)) == len(columns)
        edges = [self.column(r, c)[1] for c in columns]
        if failure in ('function', 'inverse'):
            a, b = edges
            k = int(failure == 'inverse')
            assert a[k] == b[k] and a[1 - k] != b[1 - k]
        elif failure == 'involution':
            assert sign == -1
            (a, b), (c, d) = edges
            assert b == c and a != d
        elif failure == 'fixed_reflection':
            assert sign == -1
            (a, b), (c, d) = edges
            assert a == b and c == d and a != c
        elif failure == 'fixed_rotation':
            assert sign == 1
            (a, b), (c, d) = edges
            assert a == b and c != d
        else:
            assert failure == 'short_cycle' and sign == 1
            assert 1 < len(edges) < self.prime and len({a for a, _ in edges}) == len(edges)
            assert all(b == c for (_, b), (c, _) in zip(edges, edges[1:] + edges[:1]))

    def check_registered(self, reason, explanations, run_signs, negatives, reverse):
        explanation = explanations[reason['index']]
        if reason['kind'] == 'registered_reflection':
            r = explanation['runs'][-1]
            assert run_signs[r] == -1
            edges = [self.column(r, c)[1] for c in explanation['reflection_columns']]
            inverse_union = dict()
            conflict = False
            for a, b in (*edges, *((b, a) for a, b in edges)):
                conflict |= a in inverse_union and inverse_union[a] != b
                inverse_union[a] = b
            assert conflict
            return 0
        proof = explanation['proofs'][reason['branch']]
        orientation = dict(proof['polarity'])
        assert all(run_signs[r] == s for r, s in orientation.items())
        total, offsets = Counter(), Counter()
        used = set()
        for r, c, k in proof['terms']:
            assert (r, c) not in used and abs(k) == 1
            used.add((r, c))
            (a, b), _ = self.column(r, c)
            add(total, self.literal_equation(b, negatives, reverse), k)
            add(total, self.literal_equation(a, negatives, reverse), -k * orientation[r])
            offsets[r] += k
        a, b = proof['pair']
        factor = proof['factor']
        assert not any(offsets.values()) and a != b and abs(factor) == 1
        assert nonzero(total) == {('name', a): factor, ('name', b): -factor}
        return len(used)

    def check_field(self, reason, signature, reset, deadline):
        ratios = self.ties_at(signature, reset)
        negatives = self.action_signs(signature)
        reverse = {i + 1 for i in self.selected(reset)}
        if reason['kind'] == 'collision':
            a, b = reason['pair']
            assert a != b and {a, b} <= self.names
            total, used = Counter(), set()
            for i, scale in reason['terms']:
                assert 0 <= i < len(self.ties) and i not in used and 0 < scale < self.prime
                used.add(i)
                add(total, self.literal_tie(i, ratios[i], negatives, reverse), scale)
            assert nonzero(total, self.prime) == {('name', a): 1, ('name', b): self.prime - 1}
            return {'field_terms': len(used)}
        assert reason['kind'] == 'finite'
        rows = [self.literal_tie(i, ratio, negatives, reverse) for i, ratio in enumerate(ratios)]
        variables = sorted(set(self.current.values()))
        idx = {key: i for i, key in enumerate(variables)}
        rref, pivots = dense_rref([[row.get(key, 0) for key in variables] for row in rows],
                                  len(variables), self.prime)
        free = set(range(len(variables))) - set(pivots)
        named = [idx['name', glyph] for glyph in sorted(self.names)]
        forms = {j: {j: 1} for j in free}
        forms.update({j: {k: -row[k] % self.prime for k in free if row[k]} for j, row in zip(pivots, rref)})
        # A private parameter can move its remaining name to any unused site.
        # Remove that name, using a reverse elimination to fill it after any feasible assignment.
        use = Counter(k for j in named for k in forms[j])
        while True:
            remove = next((j for j in named if any(use[k] == 1 for k in forms[j])), None)
            if remove is None:
                break
            use.subtract(forms[remove].keys())
            named.remove(remove)
        active = sorted(k for k, n in use.items() if n)
        total = self.prime ** len(active)
        if total > 100_000:
            return None
        for values in product(range(self.prime), repeat=len(active)):
            checkpoint(deadline)
            parameters = dict(zip(active, values))
            coords = [sum(parameters[k] * v for k, v in forms[j].items()) % self.prime for j in named]
            assert len(set(coords)) < len(coords)
        return {'finite_replayed': total}
