"""Original fixed-top displacement clauses and exact dihedral witnesses."""

from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/work/W333'))
from commute_linear import add_scaled


@dataclass(frozen=True)
class Step:
    panel: int
    time: int
    previous: int
    current: int
    action: int
    prefix: int

    @property
    def edge(self):
        return tuple(sorted((self.previous, self.current)))


class Model:
    def __init__(self, words, rows, prime):
        assert len(words) == len(rows) and all(len(w) == len(r) for w, r in zip(words, rows))
        self.words, self.rows, self.prime = words, rows, prime
        self.cards = tuple(sorted(set().union(*rows)))
        self.start = prime
        assert all(0 <= card < prime for card in self.cards)
        assert len(self.cards) >= 2
        self.actions = tuple(dict.fromkeys(action for word in words for action in word))
        self.action_index = {action: i for i, action in enumerate(self.actions)}
        self.steps, self.clauses = [], []
        self.first = {}
        for panel, (word, row) in enumerate(zip(words, rows)):
            prefix, previous = 0, self.start
            for time, (action, current) in enumerate(zip(word, row), 1):
                index = len(self.steps)
                self.steps.append(Step(panel, time, previous, current, action, prefix))
                first = self.first.setdefault(action, index)
                if first != index:
                    self.clauses.append((first, index))
                prefix ^= 1 << self.action_index[action]
                previous = current

    def branch(self, clause, negative):
        a, b = (self.steps[i] for i in self.clauses[clause])
        row = {}
        sign = 1 if negative else -1
        for column, weight in ((b.current, 1), (b.previous, -1),
                               (a.current, sign), (a.previous, -sign)):
            add_scaled(row, {column: 1}, weight, self.prime)
        return row, a.prefix ^ b.prefix

    def witness(self, chart, negative_actions=None):
        result = {'coordinates': {card: chart[card] for card in self.cards}, 'start': chart[self.start]}
        if negative_actions is not None:
            moves = {}
            for action, index in self.first.items():
                step = self.steps[index]
                preceding = (-1) ** (bin(step.prefix & negative_actions).count('1') % 2)
                sign = -1 if negative_actions & (1 << self.action_index[action]) else 1
                shift = preceding * (chart[step.current] - chart[step.previous]) - (sign - 1) * chart[self.start]
                moves[action] = [sign, shift % self.prime]
            result['moves'] = moves
        return result


def physical_rows(words, deck, pullbacks, top):
    """Forward movement of each card to the inverse-pullback destination."""
    inverse = {}
    for action, pullback in pullbacks.items():
        assert sorted(pullback) == list(range(len(deck)))
        inverse[action] = [site for _, site in sorted((old, new) for new, old in enumerate(pullback))]
    result = []
    for word in words:
        state, reads = list(deck), []
        for action in word:
            moved = [None] * len(deck)
            for old, card in enumerate(state):
                moved[inverse[action][old]] = card
            state = moved
            reads.append(state[top])
        result.append(tuple(reads))
    return tuple(result)


def check_witness(words, rows, prime, witness, full):
    """Check every raw distance, physical read and reverse prefix independently."""
    coords, top = witness['coordinates'], witness['start']
    assert set(coords) == set().union(*rows)
    assert 0 <= top < prime and all(0 <= v < prime for v in coords.values())
    assert len(set(coords.values())) == len(coords)
    assert [coords[k] for k in sorted(coords)[:2]] == [0, 1]
    distances = defaultdict(list)
    for sequence, observations in zip(words, rows):
        previous = top
        for action, card in zip(sequence, observations):
            signed = (coords[card] - previous) % prime
            distances[action].append(min(signed, (-signed) % prime))
            previous = coords[card]
    assert all(len(set(values)) == 1 for values in distances.values())
    receipt = {'observations': sum(map(len, rows)), 'unsigned_ties': sum(len(v) - 1 for v in distances.values())}
    if full:
        moves = witness['moves']
        assert set(moves) == set(distances)
        assert all(sign in (-1, 1) and 0 <= shift < prime for sign, shift in moves.values())
        deck = [None] * prime
        for letter, site in coords.items():
            deck[site] = letter
        for site in range(prime):
            if deck[site] is None:
                deck[site] = -1 - site
        pullbacks = {action: [(sign * x + shift) % prime for x in range(prime)]
                     for action, (sign, shift) in moves.items()}
        assert physical_rows(words, deck, pullbacks, top) == rows
        visits = coupled = 0
        for word, row in zip(words, rows):
            previous, orientation = top, 1
            for time, (action, glyph) in enumerate(zip(word, row), 1):
                site = top
                for earlier in reversed(word[:time]):
                    site = pullbacks[earlier][site]
                    visits += 1
                assert site == coords[glyph]
                sign, shift = moves[action]
                assert (site - previous - orientation * ((sign - 1) * top + shift)) % prime == 0
                coupled += 1
                previous = site
                orientation *= sign
        receipt.update(reverse_actions=visits, coupled_observations=coupled)
    return receipt
