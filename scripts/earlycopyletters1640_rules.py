"""Transport observed glyph arrows along guarded copies of practice text."""

from collections import defaultdict, deque
from dataclasses import dataclass
from itertools import combinations

Cell = tuple[int, int]


@dataclass(frozen=True)
class Relation:
    left: Cell
    right: Cell
    equal: bool
    guards: frozenset[str]

    def holds(self, letter):
        return (letter(self.left) == letter(self.right)) == self.equal


def insert_minimal(options, guards, proof):
    """Retain independent sufficient guard sets and one proof of each."""
    if any(existing <= guards for existing in options):
        return False
    for existing in list(options):
        if guards < existing:
            del options[existing]
    options[guards] = proof
    return True


class CopyRules:
    def __init__(self, cipher, spans):
        self.cipher = cipher
        self.guards = tuple(guard for guard, *_ in spans)
        assert len(set(self.guards)) == len(self.guards)
        self.ties = []
        incident = defaultdict(list)
        for guard, i, s, j, t, length in spans:
            assert length > 0 and i != j
            assert 0 <= s <= len(cipher[i]) - length and 0 <= t <= len(cipher[j]) - length
            for k in range(length):
                left, right = sorted(((i, s+k), (j, t+k)))
                self.ties.append(Relation(left, right, True, frozenset({guard})))
                incident[left].append((right, guard))
                incident[right].append((left, guard))

        # All paths are between source cells, never between equal-looking glyphs.
        aligned = {}
        for start in sorted(incident):
            reachable = defaultdict(dict)
            empty = frozenset()
            reachable[start][empty] = ()
            queue = deque([(start, empty)])
            while queue:
                here, guards = queue.popleft()
                if guards not in reachable[here]:
                    continue
                path = reachable[here][guards]
                for nxt, guard in incident[here]:
                    support = guards | {guard}
                    if insert_minimal(reachable[nxt], support, path + ((here, nxt, guard),)):
                        queue.append((nxt, support))
            for other, supports in sorted(reachable.items()):
                if start < other:
                    aligned[start, other] = supports
        self.aligned = aligned

        projected = defaultdict(dict)
        self.runs = 0
        for left, right in aligned:
            if self.shift_pair(left, right, -1) in aligned:
                continue
            run = []
            pair = left, right
            while pair in aligned:
                run.append(pair)
                pair = self.shift_pair(*pair, 1)
            terminal_left, terminal_right = pair
            if any(clock >= len(cipher[body]) for body, clock in pair):
                continue
            self.runs += 1
            tx, ty = map(self.glyph, pair)
            # M = E D^-1 survives every common update. An arrow first
            # observed at offset k needs equality from k through the last
            # update only, including each path that justifies those ties.
            suffix_supports = {frozenset(): ()}
            for arrow in reversed(run):
                supports = {}
                for before, path in aligned[arrow].items():
                    for after, rest in suffix_supports.items():
                        insert_minimal(supports, before | after, (path,) + rest)
                suffix_supports = supports
                x, y = map(self.glyph, arrow)
                if x != tx and y != ty:
                    continue
                direction = "match" if x == tx and y == ty else "image" if x == tx else "preimage"
                equal = direction == "match"
                for guards, paths in supports.items():
                    proof = dict(arrow=arrow, arrow_glyphs=(x, y), terminal_glyphs=(tx, ty),
                                 paths=paths, direction=direction, run_start=run[0])
                    insert_minimal(projected[terminal_left, terminal_right, equal], guards, proof)
        self.projected = {
            Relation(left, right, equal, guards): proof
            for (left, right, equal), proofs in sorted(projected.items())
            for guards, proof in sorted(proofs.items(), key=lambda row: sorted(row[0]))
        }

    @staticmethod
    def shift_pair(left, right, step):
        return (left[0], left[1]+step), (right[0], right[1]+step)

    def glyph(self, cell):
        body, clock = cell
        return self.cipher[body][clock]

    def summary(self, crib):
        known = {(body, clock) for body, row in enumerate(crib)
                 for clock, letter in enumerate(row) if letter is not None}
        implied = set(known)
        for left, right in self.aligned:
            if left in known or right in known:
                implied.update((left, right))
        useful = [rule for rule in self.projected
                  if (rule.left not in implied or rule.right not in implied)
                  and (rule.left, rule.right) not in self.aligned]
        return dict(nominal_known=len(known), direct_tie_known=len(implied),
                    direct_tie_clauses=len(self.ties), terminal_runs=self.runs,
                    terminal_equal=sum(rule.equal for rule in self.projected),
                    terminal_unequal=sum(not rule.equal for rule in self.projected),
                    useful_terminal_relations=len(useful),
                    useful_bridge_equalities=sum(rule.equal and
                        ((rule.left in implied) != (rule.right in implied)) for rule in useful),
                    useful=[dict(left=rule.left, right=rule.right, equal=rule.equal,
                                 guards=sorted(rule.guards), **self.projected[rule])
                            for rule in useful])


def at(text):
    return lambda cell: text[cell[0]][cell[1]]
