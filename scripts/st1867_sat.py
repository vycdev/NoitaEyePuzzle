"""Exact common-reset tracker for fixed moves in the Noita puzzle."""
from dataclasses import dataclass
from functools import cache
from time import process_time

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Cadical195

DEPTHS = (25, 40, 60, 100)
REACH = 12


@dataclass
class Read:
    parent: int
    glyph: int
    positions: list


def opening_tree(cipher, merge=True):
    """Clock-major reads, with archived message order breaking ties."""
    nodes, edges = [], {}
    parents = [-1] * len(cipher)
    for t in range(max(map(len, cipher))):
        for b, body in enumerate(cipher):
            if t >= len(body):
                continue
            parent, glyph = parents[b], body[t]
            tag = (parent, glyph) if merge and glyph >= 0 else (b, t, -1)
            index = edges.get(tag)
            if index is None:
                index = edges[tag] = len(nodes)
                nodes.append(Read(parent, glyph, []))
            nodes[index].positions.append((b, t))
            parents[b] = index
    return nodes


def physical(cipher, paths, reset, bank, pulls, n, k, adjacent=False):
    """Replay from the reset using physical deck positions."""
    assert len(set(bank)) == k and all(0 <= r < n for r in bank)
    assert adjacent or all((r + 1) % n not in bank for r in bank)
    assert sorted(reset) == list(range(n))
    count = 0
    for body, path in zip(cipher, paths, strict=True):
        deck = list(reset)
        for glyph, r in zip(body, path, strict=True):
            assert r in bank and (glyph < 0 or glyph == deck[r])
            deck = [deck[p] for p in pulls[r]]
            count += glyph >= 0
    return count


@cache
def return_domains(pulls, n, k, adjacent):
    """Exact single-card projection with a relaxation of the interior bank.

    At each intervening clock the reader must be pairwise compatible
    with both endpoints. Different interior clocks need not agree on
    the bank. This gives necessary return and nonreturn conditions.
    """
    forwards = [[row.index(q) for q in range(n)] for row in pulls]

    def compatible(a, b):
        return a == b or (k > 1 and (adjacent or (a - b) % n not in (1, n - 1)))

    allowed = [set() for _ in range(REACH + 1)]
    forced = [set() for _ in range(REACH + 1)]
    for dest in range(n):
        if not compatible(0, dest):
            continue
        interior = [r for r in range(n) if compatible(0, r) and compatible(dest, r)
                    and (k > 2 or len({0, r, dest}) <= k)]
        transitions = [set(forwards[r][q] for r in interior) for q in range(n)]
        positions = {forwards[0][0]}
        for gap in range(1, REACH + 1):
            if dest in positions:
                allowed[gap].add(dest)
                if len(positions) == 1:
                    forced[gap].add(dest)
            positions = set().union(*(transitions[q] for q in positions))
    return tuple(map(frozenset, allowed)), tuple(map(frozenset, forced))


class Tracker:
    def __init__(self, cipher, pulls, n, k, maximum, *, anchor=True,
                 adjacent=False, guards=False, merge=True):
        self.n, self.k, self.pulls, self.adjacent = n, k, pulls, adjacent
        self.nodes = opening_tree(cipher, merge)[:maximum]
        self.anchor = anchor
        self.guards = guards
        self.solver = Cadical195()
        self.ids = IDPool()
        self.clauses = 0
        self.buffer = []
        self.bits = (n - 1).bit_length()
        self.truth = self.fresh()[0]
        self.add([self.truth])
        self.bank = self.fresh(n)
        self.cardinality(self.bank, k, exact=True)
        if not adjacent:
            for r, lit in enumerate(self.bank):
                self.add([-lit, -self.bank[(r + 1) % n]])

        self.domain = [r for r in range(n) if not anchor or adjacent or r not in (1, n - 1)]
        self.choice = []
        self.observations = []
        self.names = {}
        self.occupied = [[] for _ in range(n)]
        self.decks = {}
        self.root = [tuple(self.truth if q & (1 << b) else -self.truth
                           for b in range(self.bits)) for q in range(n)]
        self.allowed, self.forced = return_domains(pulls, n, k, adjacent)
        self.same_parent = {}
        self.routes = [[] for _ in range(n)]
        for r in self.domain:
            for j, q in enumerate(pulls[r]):
                if q != (j + 1) % n:
                    self.routes[j].append((r, q))
        self.cut_clauses = 0

    def close(self):
        self.solver.delete()

    def fresh(self, count=1):
        return [self.ids.id() for _ in range(count)]

    def add(self, clause):
        if self.truth in clause and len(clause) > 1:
            return
        if len(clause) > 1:
            clause = [lit for lit in clause if lit != -self.truth]
        self.buffer.append(clause)
        self.clauses += 1
        if len(self.buffer) >= 4096:
            self.flush()

    def flush(self):
        self.solver.append_formula(self.buffer)
        self.buffer.clear()

    def cardinality(self, literals, bound, exact=False):
        method = CardEnc.equals if exact else CardEnc.atmost
        formula = method(lits=literals, bound=bound, vpool=self.ids, encoding=EncType.seqcounter)
        for clause in formula.clauses:
            self.add(clause)

    def equal(self, left, right, prefix):
        for a, b in zip(left, right, strict=True):
            if a != b:
                self.add([*prefix, -a, b])
                self.add([*prefix, a, -b])

    def name(self, glyph):
        if glyph not in self.names:
            bits, placements = self.fresh(self.bits), self.fresh(self.n)
            self.names[glyph] = bits
            self.cardinality(placements, 1, exact=True)
            for q, lit in enumerate(placements):
                self.equal(bits, self.root[q], [-lit])
                for prior in self.occupied[q]:
                    self.add([-lit, -prior])
                self.occupied[q].append(lit)
        return self.names[glyph]

    def deck_after(self, i):
        result = self.decks.get(i)
        if result is not None:
            return result
        parent = self.nodes[i].parent
        before = self.root if parent < 0 else self.decks[parent]
        choices = self.choice[i]
        if len(choices) == 1:
            result = [before[q] for q in self.pulls[next(iter(choices))]]
        else:
            result = []
            for j in range(self.n):
                default = (j + 1) % self.n
                routes = {}
                for r, source in self.routes[j]:
                    routes.setdefault(before[source], []).append(choices[r])
                baseline = before[default]
                routes.pop(baseline, None)
                if not routes:
                    result.append(baseline)
                    continue
                value = self.fresh(self.bits)
                fallback = [lit for group in routes.values() for lit in group]
                self.equal(value, baseline, fallback)
                for source, group in routes.items():
                    if len(group) == 1:
                        select = group[0]
                    else:
                        select = self.fresh()[0]
                        self.add([-select, *group])
                        for lit in group:
                            self.add([-lit, select])
                    self.equal(value, source, [-select])
                result.append(tuple(value))
        self.decks[i] = result
        return result

    def pair_cuts(self, i, choices, observation):
        node = self.nodes[i]
        ancestor = node.parent
        for gap in range(1, REACH + 1):
            if ancestor < 0:
                break
            previous = self.nodes[ancestor]
            if previous.glyph >= 0:
                earlier = self.choice[ancestor]
                guard = [-observation, -self.observations[ancestor]] if self.guards else []
                if previous.glyph == node.glyph:
                    offsets = self.allowed[gap]
                    for r, lit in earlier.items():
                        clause = [*guard, -lit, *(choices[s] for d in sorted(offsets)
                                                 if (s := (r + d) % self.n) in choices)]
                        self.add(clause)
                        self.cut_clauses += 1
                elif self.forced[gap]:
                    for r, lit in earlier.items():
                        for d in sorted(self.forced[gap]):
                            s = (r + d) % self.n
                            if s in choices:
                                self.add([*guard, -lit, -choices[s]])
                                self.cut_clauses += 1
            ancestor = previous.parent

    def extend(self, depth):
        previous_depth = len(self.choice)
        for i in range(previous_depth, min(depth, len(self.nodes))):
            node = self.nodes[i]
            before = self.root if node.parent < 0 else self.deck_after(node.parent)
            domain = [0] if i == 0 and self.anchor else self.domain
            choices = dict(zip(domain, self.fresh(len(domain)), strict=True))
            self.choice.append(choices)
            self.cardinality(list(choices.values()), 1, exact=True)
            for r, lit in choices.items():
                self.add([-lit, self.bank[r]])
            observation = self.fresh()[0] if self.guards and node.glyph >= 0 else self.truth
            self.observations.append(observation)
            if node.glyph >= 0:
                name = self.name(node.glyph)
                guard = [-observation] if self.guards else []
                for r, lit in choices.items():
                    self.equal(name, before[r], [*guard, -lit])
                self.pair_cuts(i, choices, observation)
                siblings = self.same_parent.setdefault(node.parent, [])
                for j in siblings:
                    if self.nodes[j].glyph != node.glyph:
                        prefix = [*guard, -self.observations[j]] if self.guards else []
                        for r, lit in choices.items():
                            if r in self.choice[j]:
                                self.add([*prefix, -lit, -self.choice[j][r]])
                siblings.append(i)
        self.flush()

    def assumptions(self, bank=None, paths=None, reset=None):
        literals = []
        if bank is not None:
            literals.extend(lit if r in bank else -lit for r, lit in enumerate(self.bank))
        if paths is not None:
            for i, choice in enumerate(self.choice):
                for b, t in self.nodes[i].positions:
                    r = paths[b][t]
                    if r >= 0:
                        literals.append(choice.get(r, -self.truth))
        if reset is not None:
            for glyph, bits in self.names.items():
                position = reset.index(glyph)
                literals.extend(lit if position & (1 << b) else -lit
                                for b, lit in enumerate(bits))
        return literals

    def solve(self, stop, assumptions=()):
        calls = 0
        outcome = None
        while process_time() < stop:
            # Conflict slices preserve learned clauses and let the CPU clock
            # govern the limit on a heavily shared Mac.
            self.solver.conf_budget(300)
            outcome = self.solver.solve_limited(assumptions=list(assumptions))
            calls += 1
            if outcome is not None:
                break
        if process_time() >= stop:
            outcome = None
        return outcome, calls

    def witness(self):
        model = {lit for lit in self.solver.get_model() if lit > 0}
        mapping = {sum(1 << b for b, lit in enumerate(bits) if lit in model): glyph
                   for glyph, bits in self.names.items()}
        remaining = iter(sorted(set(range(self.n)) - self.names.keys()))
        reset = [mapping[q] if q in mapping else next(remaining) for q in range(self.n)]
        bank = [r for r, lit in enumerate(self.bank) if lit in model]
        message_count = max(b for node in self.nodes for b, _ in node.positions) + 1
        paths = [[] for _ in range(message_count)]
        for node, choices in zip(self.nodes, self.choice):
            r = next(r for r, lit in choices.items() if lit in model)
            for b, t in node.positions:
                assert len(paths[b]) == t
                paths[b].append(r)
        return paths, reset, bank


def decision(cipher, pulls, n, k, depth, cap, *, bank=None, paths=None, reset=None,
             adjacent=False):
    started = process_time()
    tracker = Tracker(cipher, pulls, n, k, depth, anchor=bank is None and paths is None
                      and reset is None, adjacent=adjacent)
    try:
        tracker.extend(depth)
        value, calls = tracker.solve(started + cap, tracker.assumptions(bank, paths, reset))
        result = {"verdict": {True: "SAT", False: "UNSAT", None: "CAP"}[value],
                  "calls": calls, "clauses": tracker.clauses}
        if value:
            found, start, readers = tracker.witness()
            assert bank is None or set(readers) == set(bank)
            assert paths is None or all(paths[b][t] in (-1, r)
                                        for b, path in enumerate(found) for t, r in enumerate(path))
            assert reset is None or all(start[reset.index(g)] == g for g in tracker.names)
            result["replayed"] = physical([cipher[b][:len(p)] for b, p in enumerate(found)],
                                          found, start, readers, pulls, n, k, adjacent)
        return {**result, "cpu_seconds": process_time() - started}
    finally:
        tracker.close()
