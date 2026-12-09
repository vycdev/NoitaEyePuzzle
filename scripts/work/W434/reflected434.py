"""Exact reflected-reset action-word feasibility over a prime cycle."""

from collections import Counter
from pathlib import Path
import sys
from time import process_time

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / 'scripts/work' / item) for item in ('W398', 'W414')]
from column_transport import reconstruct, independent_inventory
from commute_linear import BudgetReached, Echelon, add_scaled, checkpoint, find_injective
from dihedral414 import MaskedModel, collision_rows, erase
from projected import parity, projection


FINITE_LIMIT = 100_000


def sign(mask, bits):
    return -1 if parity(mask & bits) else 1


def reset_sign(panel, bits):
    return 1 if panel == 0 or not bits & (1 << (panel - 1)) else -1


def glyph_at(rows, cell):
    p, t = cell
    return rows[p][t - 1]


def retained_columns(rows, shape):
    return tuple({
        c: (glyph_at(rows, a), glyph_at(rows, b))
        for c, (a, b) in zip(ids, positions)
        if glyph_at(rows, a) is not None and glyph_at(rows, b) is not None
    } for ids, positions in zip(shape[2], shape[3]))


def local_obstructions(columns, prime):
    """Return small necessary-condition failures of a single run transport."""
    forward, backward = {}, {}
    fixed, moved = {}, []
    for c, (a, b) in columns.items():
        if a in forward and forward[a][0] != b:
            proof = ('function', (forward[a][1], c))
            return {1: proof, -1: proof}
        if b in backward and backward[b][0] != a:
            proof = ('inverse', (backward[b][1], c))
            return {1: proof, -1: proof}
        forward[a], backward[b] = (b, c), (a, c)
        if a == b:
            fixed.setdefault(a, c)
        else:
            moved.append(c)
    failures = {}
    for a, (b, c) in forward.items():
        if b in forward and forward[b][0] != a:
            failures[-1] = 'involution', (c, forward[b][1])
            break
    if -1 not in failures and len(fixed) >= 2:
        failures[-1] = 'fixed_reflection', tuple(fixed.values())[:2]
    if fixed and moved:
        failures[1] = 'fixed_rotation', (next(iter(fixed.values())), moved[0])
    elif moved:
        visited = set()
        for start in forward:
            path, cur = {}, start
            while cur in forward and cur not in visited and cur not in path:
                nxt, c = forward[cur]
                path[cur] = c
                cur = nxt
            visited.update(path)
            if cur in path:
                cycle = tuple(list(path.values())[list(path).index(cur):])
                if 1 < len(cycle) < prime:
                    failures[1] = 'short_cycle', cycle
                    break
    return failures


def registered_valid(proof, columns):
    sigma = dict(proof['polarity'])
    named, offsets = Counter(), Counter()
    for r, c, k in proof['terms']:
        if c not in columns[r]:
            return False
        a, b = columns[r][c]
        named[b] += k
        named[a] -= k * sigma[r]
        offsets[r] += k
    a, b = proof['pair']
    return (not any(offsets.values()) and a != b and
            {g: k for g, k in named.items() if k} ==
            {a: proof['factor'], b: -proof['factor']})


def reflection_conflict(edges):
    paired = set(edges) | {(b, a) for a, b in edges}
    return len({a for a, _ in paired}) < len(paired)


class Reflected(MaskedModel):
    def __init__(self, words, rows, prime, shape=None, explanations=()):
        super().__init__(words, rows, prime)
        self.basis, self.forms = projection(self)
        self.rank = len(self.basis)
        self.signatures = 1 << self.rank
        self.resets = 1 << (len(words) - 1)
        self.alternatives = []
        self.action_index = {a: i for i, a in enumerate(self.actions)}
        self.reset_forms = []
        for i, (left, right) in enumerate(self.clauses):
            a, b = self.steps[left], self.steps[right]
            self.reset_forms.append(self.panel_bit(a.panel) ^ self.panel_bit(b.panel))
            choices = [self.row(i, s) for s in (0, 1)]
            for row in choices:
                row.pop(self.start, None)
            self.alternatives.append(choices)
        self.tie_masks = [form | (reset << self.rank)
                          for form, reset in zip(self.forms, self.reset_forms)]
        self.run_masks, self.run_reasons = [], []
        self.short = []
        if shape is None:
            return
        visit_form = {later: mask for (_, later), mask in zip(self.clauses, self.tie_masks)}
        index = {(step.panel, step.time): i for i, step in enumerate(self.steps)}
        for p, t, q, u, size in shape[0]:
            masks = set()
            for k in range(size):
                a, b = index[p, t + k + 1], index[q, u + k + 1]
                assert self.steps[a].action == self.steps[b].action
                masks.add(visit_form.get(a, 0) ^ visit_form.get(b, 0))
            assert len(masks) == 1
            self.run_masks.append(masks.pop())
        columns = retained_columns(rows, shape)
        for i, explanation in enumerate(explanations):
            r = explanation['runs'][-1]
            selected = explanation['reflection_columns']
            if all(c in columns[r] for c in selected) and reflection_conflict(
                    [columns[r][c] for c in selected]):
                self.short.append((((r, -1),), {'kind': 'registered_reflection', 'index': i}))
            for j, proof in enumerate(explanation['proofs']):
                if registered_valid(proof, columns):
                    self.short.append((tuple(map(tuple, proof['polarity'])),
                                       {'kind': 'registered_sum', 'index': i, 'branch': j}))
        for r, edges in enumerate(columns):
            for sigma, (failure, cols) in local_obstructions(edges, prime).items():
                self.run_reasons.append((((r, sigma),),
                                         {'kind': 'run', 'run': r, 'failure': failure, 'columns': cols}))

    @staticmethod
    def panel_bit(panel):
        return 0 if panel == 0 else 1 << (panel - 1)

    def raw_mask(self, tie):
        a, b = (self.steps[i] for i in self.clauses[tie])
        return a.prefix ^ b.prefix

    def lift(self, signature):
        """One complete action-sign vector giving the requested quotient."""
        pivots = {}
        for i, tie in enumerate(self.basis):
            row, rhs = self.raw_mask(tie), (signature >> i) & 1
            while row.bit_length() in pivots:
                prior, bit = pivots[row.bit_length()]
                row ^= prior
                rhs ^= bit
            assert row
            pivots[row.bit_length()] = row, rhs
        answer = 0
        for lead, (row, rhs) in sorted(pivots.items()):
            answer |= (rhs ^ parity(row & answer)) << (lead - 1)
        assert all(parity(self.raw_mask(i) & answer) == parity(form & signature)
                   for i, form in enumerate(self.forms))
        return answer

    def make_witness(self, chart, reset, signature):
        negative = self.lift(signature)
        coordinates = {g: chart[g] for g in self.cards}
        unassigned = sorted(set(range(self.prime)) - set(coordinates.values()))
        coordinates.update(zip(sorted(set(range(self.prime)) - set(coordinates)), unassigned))
        cards_at = {site: g for g, site in coordinates.items()}
        moves = {}
        for action, i in self.first.items():
            step = self.steps[i]
            a = sign(1 << self.action_index[action], negative)
            displacement = (chart[step.current] - chart[step.previous]) * reset_sign(step.panel, reset)
            pullback_shift = displacement * sign(step.prefix, negative)
            moves[action] = [a, (-a * pullback_shift) % self.prime]
        return {'reset': reset, 'signature': signature, 'coordinates': coordinates, 'moves': moves,
                'predictions': [[p, t, cards_at[chart[var]]] for (p, t), var in self.erased.items()]}

    def field(self, polarities):
        system = Echelon(self.prime)
        for i, alternatives in enumerate(self.alternatives):
            system.insert(alternatives[(polarities >> i) & 1].copy(), i)
        return system

    def complete_field(self, system, deadline):
        positions = [site for site in self.variables if site != self.start]
        forms = {site: system.reduce({site: 1})[0] for site in positions}
        remaining = set(self.cards)
        peel = []
        parameters = {}
        while remaining:
            appearances = Counter(v for card in remaining for v in forms[card])
            private = {card: min(v for v in forms[card] if appearances[v] == 1)
                       for card in sorted(remaining)
                       if any(appearances[v] == 1 for v in forms[card])}
            if not private:
                break
            peel.extend(private.items())
            remaining.difference_update(private)
        active = sorted(set().union(*(forms[g] for g in remaining)))
        # W333's first row is a non-injective dummy. Keep top at zero and use no translation gauge.
        dense = [(0,) * (len(active) + 1)]
        dense.extend((0, *(forms[g].get(v, 0) for v in active)) for g in sorted(remaining))
        values, nodes = find_injective(dense, self.prime, deadline)
        if values is None:
            return None, nodes, len(active)
        parameters.update(zip(active, values))

        def evaluate(form):
            return sum(c * parameters.get(v, 0) for v, c in form.items()) % self.prime

        used = {evaluate(forms[g]) for g in remaining}
        for card, private in reversed(peel):
            site = next(x for x in range(self.prime) if x not in used)
            factor = pow(forms[card][private], -1, self.prime)
            parameters[private] = (site - evaluate(forms[card])) * factor % self.prime
            used.add(site)
        return {self.start: 0, **{site: evaluate(form) for site, form in forms.items()}}, nodes, len(active)

    def field_face(self, polarities, deadline):
        field = self.field(polarities)
        collision = next(collision_rows(self, field), None)
        if collision:
            return collision, None, 0
        chart, nodes, dimension = self.complete_field(field, deadline)
        if chart is not None:
            return None, chart, nodes
        if self.prime ** dimension <= FINITE_LIMIT:
            return {'kind': 'finite', 'free_dimension': dimension}, None, nodes
        return None, None, nodes

    def solve(self, deadline, stop_at_witness=True):
        result = {'basis_ties': self.basis, 'reasons': [], 'faces': [], 'witnesses': {},
                  'finite_nodes': 0, 'cache_hits': 0, 'field_calls': 0}
        reason_index, cache = {}, {}
        table = {}
        for orientations in range(1 << len(self.run_masks)):
            for signs, reason in (*self.short, *self.run_reasons):
                if all(sign(1 << r, orientations) == sigma for r, sigma in signs):
                    table[orientations] = reason
                    break
        try:
            for joint in range(self.resets * self.signatures):
                checkpoint(deadline)
                run_bits = sum(parity(mask & joint) << i for i, mask in enumerate(self.run_masks))
                reason, chart = table.get(run_bits), None
                if reason is None:
                    polarities = sum(parity(mask & joint) << i for i, mask in enumerate(self.tie_masks))
                    if polarities in cache:
                        reason, chart = cache[polarities]
                        result['cache_hits'] += 1
                    else:
                        result['field_calls'] += 1
                        try:
                            reason, chart, nodes = self.field_face(
                                polarities, min(deadline, process_time() + 4))
                            result['finite_nodes'] += nodes
                            cache[polarities] = reason, chart
                        except BudgetReached:
                            reason, chart = None, None
                if reason is not None:
                    key = repr(reason)
                    if key not in reason_index:
                        reason_index[key] = len(result['reasons'])
                        result['reasons'].append(reason)
                    result['faces'].append(reason_index[key])
                elif chart is not None:
                    result['faces'].append(-2)
                    reset, signature = divmod(joint, self.signatures)
                    result['witnesses'][joint] = self.make_witness(chart, reset, signature)
                    if stop_at_witness:
                        break
                else:
                    result['faces'].append(-1)
        except BudgetReached:
            pass
        return result
