"""Exact SAT for window transports, with independently replayed lazy move clauses."""
from collections import defaultdict, deque
from time import process_time

from pysat.card import CardEnc, EncType
from pysat.solvers import Solver

from mf1956_model import Formula
from wl2011_cases import source_parts, word_clauses
from wl2011_replay import verify, visible_cells


def opening_states(packet):
    """Every pre-read deck through a shared prefix, including its fork, is equal."""
    states = {}
    for i, length in enumerate(packet["lengths"]):
        for t in range(length + 1):
            states[i, t] = (i, t)
    for i, j, depth in packet["opening_pairs"]:
        for t in range(depth + 1):
            states[j, t] = min(states[j, t], states[i, t])
    return states


def arrows(packet, window):
    i, s, j, t, width = window
    glyphs = packet["glyphs"]
    pairs = {}
    for offset in range(width):
        pair = glyphs[i][s + offset], glyphs[j][t + offset]
        pairs.setdefault(pair, offset)
    return pairs


def closure_conflict(packet, selected):
    """Each known chart arrow holds at every consecutive aligned deck in the copy."""
    states = opening_states(packet)
    edges = defaultdict(list)
    parent = {}
    cards = {}

    def root(cell):
        parent.setdefault(cell, cell)
        cursor = cell
        while cursor != parent[cursor]:
            cursor = parent[cursor]
        while parent[cell] != cursor:
            following = parent[cell]
            parent[cell] = cursor
            cell = following
        return cursor

    def trace(start, end):
        back, queue = {start: None}, deque([start])
        while end not in back:
            current = queue.popleft()
            for target, step in edges[current]:
                if target not in back:
                    back[target] = (current, step)
                    queue.append(target)
        path = []
        node = end
        while node != start:
            previous, step = back[node]
            path.append((previous, node, step))
            node = previous
        return list(reversed(path))

    observed = {index: arrows(packet, window) for index, window in selected}
    pending = [(index, window, a, b, offset) for index, window in selected
               for (a, b), offset in observed[index].items()]
    while pending:
        for index, (i, s, j, t, width), a, b, provenance in pending:
            for lifted_at in range(width + 1):
                left = (*states[i, s + lifted_at], a)
                right = (*states[j, t + lifted_at], b)
                u, v = root(left), root(right)
                if u == v:
                    continue
                details = (index, provenance, lifted_at)
                edges[left].append((right, details))
                edges[right].append((left, details))
                first = cards.setdefault(u, {left[:2]: left})
                second = cards.setdefault(v, {right[:2]: right})
                if len(first) < len(second):
                    u, v, first, second = v, u, second, first
                common = first.keys() & second.keys()
                if common:
                    coordinate = min(common)
                    return trace(first[coordinate], second[coordinate])
                parent[v] = u
                first.update(second)
                del cards[v]
        pending = []
        # A chart arrow proved by a composed path at one aligned clock also
        # holds at every aligned clock of that same window.
        for index, window in selected:
            i, s, j, t, width = window
            for k in range(width + 1):
                left, right = states[i, s + k], states[j, t + k]
                if left == right:
                    continue
                for glyph in range(packet["n"]):
                    a = (*left, glyph)
                    if a not in parent:
                        continue
                    b = cards.get(root(a), {}).get(right)
                    if b is None or (glyph, b[2]) in observed[index]:
                        continue
                    provenance = (k, trace(a, b))
                    observed[index][glyph, b[2]] = provenance
                    pending.append((index, window, glyph, b[2], provenance))
    return None


def check_closure_proof(packet, selected, path):
    """Verify the contradiction by matching literal arrow and clock coordinates."""
    windows = dict(selected)
    start, end = path[0][0], path[-1][1]
    assert tuple(start[:2]) == tuple(end[:2]) and start[2] != end[2]
    forks = {(i, j): depth for i, j, depth in packet["opening_pairs"]}

    def same_clock(a, b):
        return a[1:] == b[1:] and (a[0] == b[0] or a[1] <= forks[tuple(sorted((a[0], b[0])))])

    def check_path(steps):
        previous = steps[0][0]
        for source, target, (index, evidence, offset) in steps:
            assert tuple(source) == tuple(previous)
            i, s, j, t, width = windows[index]
            assert 0 <= offset <= width
            if isinstance(evidence, int):
                assert 0 <= evidence < width
                glyphs = packet["glyphs"]
                g, h = glyphs[i][s + evidence], glyphs[j][t + evidence]
            else:
                seen, derivation = evidence
                check_path(derivation)
                a, b = derivation[0][0], derivation[-1][1]
                assert 0 <= seen <= width
                assert same_clock(tuple(a), (i, s + seen, a[2]))
                assert same_clock(tuple(b), (j, t + seen, b[2]))
                g, h = a[2], b[2]
            a, b = (i, s + offset, g), (j, t + offset, h)
            assert ((same_clock(tuple(source), a) and same_clock(tuple(target), b)) or
                    (same_clock(tuple(source), b) and same_clock(tuple(target), a)))
            previous = target

    check_path(path)
    return True


class Encoding:
    def __init__(self, packet, bounds, max_word, backend="cadical195"):
        self.packet = packet
        self.n = n = packet["n"]
        self.bounds, self.max_word = bounds, max_word
        self.bits = (n - 1).bit_length()
        self.solver = Solver(name=backend)
        self.f = f = Formula(self.solver)
        _, group_ids, forks = source_parts(packet | {"windows": []})
        group_lits = {g: f.new() for g in sorted(set(group_ids.values()))}
        self.flags = {cell: group_lits[g] for cell, g in group_ids.items()}
        for clause in word_clauses(packet, group_ids, forks, max_word):
            f.add([group_lits[abs(lit)] if lit > 0 else -group_lits[-lit] for lit in clause])
        self.states = opening_states(packet)
        self.decks = {(0, 0): [f.new(self.bits) for _ in range(n)]}
        self.reset = [[f.new() for _ in range(n)] for _ in range(n)]
        self.move = [[f.new() for _ in range(n)] for _ in range(n)]
        for matrix in (self.reset, self.move):
            for row in matrix:
                f.exactly_one(row)
            for column in zip(*matrix, strict=True):
                f.exactly_one(list(column))
        for p, row in enumerate(self.reset):
            for glyph, lit in enumerate(row):
                self.pin_value(self.decks[0, 0][p], glyph, [-lit])
        self.moved = [-row[p] for p, row in enumerate(self.move)]
        if bounds[0] == bounds[1]:
            f.cardinality(self.moved, bounds[0])
        else:
            self.add_bound(self.moved, bounds[1])
            self.add_bound([-lit for lit in self.moved], n - bounds[0])
        self.visible = set()
        self.transitions = []
        self.grounded = defaultdict(set)
        self.charts = {}
        self.glyph_positions = {}

    def close(self):
        self.solver.delete()

    def add_bound(self, lits, bound, guard=None):
        f = self.f
        if bound < 0:
            f.add([] if guard is None else [-guard])
        elif bound < len(lits):
            cnf = CardEnc.atmost(lits, bound=bound, top_id=f.variables, encoding=EncType.seqcounter)
            f.variables = max(f.variables, cnf.nv)
            for clause in cnf.clauses:
                f.add(clause if guard is None else [-guard, *clause])

    def pin_value(self, bits, glyph, guards):
        for bit, lit in enumerate(bits):
            self.f.add([*guards, lit if glyph >> bit & 1 else -lit])

    def value_test(self, bits, glyph, lit):
        self.pin_value(bits, glyph, [-lit])
        equals = [v if glyph >> b & 1 else -v for b, v in enumerate(bits)]
        self.f.add([lit, *(-v for v in equals)])

    def add_deck(self, cell):
        key = self.states[cell]
        if key in self.decks:
            return self.decks[key]
        i, t = key
        previous = self.add_deck((i, t - 1))
        advanced = previous[1:] + previous[:1]
        flag = self.flags[i, t - 1]
        f = self.f
        next_deck = [f.new(self.bits) for _ in range(self.n)]
        for p, (old, after) in enumerate(zip(advanced, next_deck, strict=True)):
            # If the event is ordinary or M fixes the destination, the card is unchanged.
            f.equal_bits(old, after, [flag])
            f.equal_bits(old, after, [-self.move[p][p]])
        self.decks[key] = next_deck
        self.transitions.append((flag, advanced, next_deck))
        return next_deck

    def add_visible(self, windows):
        glyphs = self.packet["glyphs"]
        for i, cells in enumerate(visible_cells(self.packet, windows)):
            for t in sorted(cells):
                cell = i, t
                if cell in self.visible:
                    continue
                self.visible.add(cell)
                glyph = glyphs[i][t]
                assert glyph is not None
                self.value_test(self.add_deck(cell)[0], glyph, self.flags[cell])
            if any(glyphs[i][t] == glyphs[i][t + 1] for t in cells if t + 1 in cells):
                self.f.add([])

    def positions(self, cell, glyph):
        key = self.states[cell], glyph
        if key not in self.glyph_positions:
            board = self.add_deck(cell)
            lits = [self.f.new() for _ in board]
            self.f.exactly_one(lits)
            for bits, lit in zip(board, lits, strict=True):
                self.value_test(bits, glyph, lit)
            self.glyph_positions[key] = lits
        return self.glyph_positions[key]

    def extend(self, indices):
        windows = [self.packet["windows"][i - 1] for i in indices]
        self.add_visible(windows)
        for idx, window in zip(indices, windows, strict=True):
            if idx in self.charts:
                continue
            self.charts[idx] = window
            i, s, j, t, width = window
            for offset in range(width):
                a, b = self.flags[i, s + offset], self.flags[j, t + offset]
                if a != b:
                    self.f.add([-a, b])
                    self.f.add([a, -b])
            for a, b in arrows(self.packet, window):
                left = self.positions((i, s), a)
                right = self.positions((j, t), b)
                self.f.equal_bits(left, right, [])

    @staticmethod
    def selected(assignment, matrix):
        return [next(i for i, var in enumerate(row) if assignment[var]) for row in matrix]

    def witness(self, assignment):
        return dict(deck=self.selected(assignment, self.reset), move=self.selected(assignment, self.move),
                    schedule=[[int(assignment[self.flags[i, t]]) for t in range(length)]
                              for i, length in enumerate(self.packet["lengths"])])

    @staticmethod
    def value(assignment, bits):
        return sum(assignment[v] << k for k, v in enumerate(bits))

    def ground_arc(self, p, q):
        seen = self.grounded[p, q]
        for index, (flag, source, destination) in enumerate(self.transitions):
            if index not in seen:
                self.f.equal_bits(source[q], destination[p], [-flag, -self.move[p][q]])
                seen.add(index)

    def complete(self, assignment, move):
        """Add real transition clauses if the relaxed model used an impossible move."""
        changed = [(p, q) for p, q in enumerate(move) if p != q]
        failed = set()
        for index, (flag, source, destination) in enumerate(self.transitions):
            if not assignment[flag]:
                continue
            for p, q in changed:
                if self.value(assignment, source[q]) != self.value(assignment, destination[p]):
                    failed.add((p, q))
                    assert index not in self.grounded[p, q]
        for p, q in sorted(failed):
            self.ground_arc(p, q)
        return bool(failed)

    def solve(self, deadline, assumptions=()):
        loops = 0
        while process_time() < deadline:
            self.solver.conf_budget(256)
            result = self.solver.solve_limited(assumptions=list(assumptions))
            if result is None:
                continue
            if result is False:
                return "UNSAT", None, loops
            assignment = bytearray(v > 0 for v in [0, *self.solver.get_model()])
            witness = self.witness(assignment)
            if not self.complete(assignment, witness["move"]):
                assert verify(self.packet, list(self.charts.values()), witness, *self.bounds, self.max_word)
                return "SAT", witness, loops
            loops += 1
        return "CAPPED", None, loops

    def pin(self, witness):
        """Assumptions for a known-key audit. Never supplied to blind runs."""
        lits = [self.reset[p][g] for p, g in enumerate(witness["deck"])]
        lits += [self.move[p][q] for p, q in enumerate(witness["move"])]
        lits += [self.flags[i, t] if flag else -self.flags[i, t]
                 for i, row in enumerate(witness["schedule"]) for t, flag in enumerate(row)]
        return list(dict.fromkeys(lits))

    def guard_count(self, lits, lower, upper):
        guard = self.f.new()
        self.add_bound(lits, upper, guard)
        self.add_bound([-lit for lit in lits], len(lits) - lower, guard)
        return guard

    def shape(self):
        return dict(clauses=self.f.clauses, variables=self.f.variables,
                    physical_transitions=len(self.transitions), grounded_arcs=len(self.grounded))
