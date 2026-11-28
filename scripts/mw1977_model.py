"""Fit a Separator space move using observed copy cells and space schedules.

An observed pair reads the same site on both sides. Equal space actions then
preserve a fixed chart between the entry decks through the retained segment.
Other glyphs are ignored. The reset, reader bank and unsupplied actions are
existential. Space site zero fixes the common rotation of all coordinates.
"""

from collections import defaultdict
import ctypes
from dataclasses import dataclass
from time import process_time

from pysat.card import ITotalizer
from pysat.solvers import Solver

from mf1956_model import Formula
from wj1969_windows import equalities


@dataclass(frozen=True)
class Segment:
    window: int
    offset: int
    span: tuple


def segments(windows):
    return [Segment(index, offset, (i, s + offset, j, t + offset, min(4, count - offset)))
            for index, (i, s, j, t, count) in enumerate(windows)
            for offset in range(0, count, 4)]


class Replay:
    def __init__(self, binary):
        self.run = ctypes.CDLL(str(binary)).mw1977_replay
        integers = ctypes.POINTER(ctypes.c_int)
        self.run.argtypes = [ctypes.c_int, ctypes.c_int, integers, integers, integers, integers]
        self.run.restype = ctypes.c_int

    def decks(self, reset, move, spaces):
        n = len(reset)
        array = ctypes.c_int * n
        schedule = (ctypes.c_int * len(spaces))(*spaces)
        storage = (ctypes.c_int * (n * (len(spaces) + 1)))()
        assert self.run(n, len(spaces), array(*reset), array(*move), schedule, storage)
        return [storage[t * n:(t + 1) * n] for t in range(len(spaces) + 1)]

    def verify(self, packet, witness):
        n = packet["n"]
        move, reset, bank, spaces, dropped = (witness[k] for k in
            ("move", "reset", "bank", "spaces", "dropped"))
        assert sorted(move) == sorted(reset) == list(range(n))
        assert sum(p != x for p, x in enumerate(move)) == packet["width"]
        assert len(bank) == len(set(bank)) == packet["readers"] and 0 in bank
        assert all((p + 1) % n not in bank for p in bank)
        cipher = packet["ciphertext"]
        for supplied, actual in zip(packet["spaces"], spaces, strict=True):
            assert len(supplied) == len(actual)
            assert all(y in (0, 1) and (x is None or x == y)
                       for x, y in zip(supplied, actual, strict=True))
        decks = [self.decks(reset, move, row) for row in spaces]
        for sid, segment in enumerate(segments(packet["windows"])):
            if sid in dropped:
                assert packet["soft"]
                continue
            i, s, j, t, width = segment.span
            chart = dict(zip(decks[i][s], decks[j][t], strict=True))
            for a in range(width):
                left, right = cipher[i][s + a], cipher[j][t + a]
                p = decks[i][s + a].index(left)
                q = decks[j][t + a].index(right)
                assert chart[left] == right and p == q and p in bank
                assert spaces[i][s + a] == spaces[j][t + a] == (p == 0)


class Routing:
    """Rearrangeable switch network. Its switch choices are shared by all decks.

    Input and output pairs form a bipartite graph of degree at most two for
    any target permutation. Alternating edge colors route the pairs through
    the two recursive subnetworks. For odd sizes the singleton-to-singleton
    path starts and ends with the upper color.
    """
    def __init__(self, f, size):
        self.size = size
        self.f = f
        self.inputs = [f.new() for _ in range(size // 2)] if size > 1 else []
        self.outputs = [f.new() for _ in self.inputs] if size > 2 else []
        self.upper = Routing(f, (size + 1) // 2) if size > 2 else None
        self.lower = Routing(f, size // 2) if size > 2 else None

    def switch(self, flag, left, right):
        if left == right:
            return left, right
        out = [tuple(self.f.new() for _ in left) for _ in range(2)]
        for x, y, target in ((left, right, out[0]), (right, left, out[1])):
            self.f.equal_bits(x, target, [flag])
            self.f.equal_bits(y, target, [-flag])
        return out

    def apply(self, row):
        if self.size == 1:
            return row
        if self.size == 2:
            return list(self.switch(self.inputs[0], *row))
        pairs = [self.switch(flag, row[2 * i], row[2 * i + 1])
                 for i, flag in enumerate(self.inputs)]
        top = self.upper.apply([p for p, _ in pairs] + (row[-1:] if self.size % 2 else []))
        bottom = self.lower.apply([q for _, q in pairs])
        result = [r for i, flag in enumerate(self.outputs) for r in self.switch(flag, top[i], bottom[i])]
        return result + (top[-1:] if self.size % 2 else [])


def decode(bits, model):
    return sum(1 << i for i, x in enumerate(bits) if model[abs(x)] == (x > 0))


class MoveModel:
    def __init__(self, packet, progress=None):
        self.packet = packet
        self.progress = progress
        self.next_progress = process_time() + 60
        self.n = n = packet["n"]
        self.width = packet["width"]
        self.bits = (n - 1).bit_length()
        self.solver = Solver(name="cadical195")
        self.f = f = Formula(self.solver)
        self.yes = f.new()
        f.add([self.yes])
        self.segments = segments(packet["windows"])
        self.soft = packet["soft"]
        self.selectors = [f.new() for _ in self.segments] if self.soft else []
        self.route = Routing(f, n)
        identity = [tuple(self.yes if x >> bit & 1 else -self.yes for bit in range(self.bits))
                    for x in range(n)]
        self.move_bits = self.route.apply(identity)
        self.arrows = {}
        self.fixed = [self.arc(i, i) for i in range(n)]
        f.cardinality(self.fixed, n - self.width)
        self.solver.set_phases(self.fixed)
        self.root = self.board()
        self.bank = [f.new() for _ in range(n)]
        f.add([self.bank[0]])
        f.cardinality(self.bank, packet["readers"])
        for i in range(n):
            f.add([-self.bank[i], -self.bank[(i + 1) % n]])
        self.transitions = []
        self.grounded_arcs = set()
        self.eager = all(x is not None for row in packet["spaces"] for x in row)
        self.calls = self.refinements = self.kept_windows = 0
        self.horizons = self.add_windows()
        self.totalizer = None
        if self.selectors:
            self.totalizer = ITotalizer(lits=[-s for s in self.selectors],
                                        ubound=len(self.selectors), top_id=f.variables)
            for clause in self.totalizer.cnf.clauses:
                f.add(clause)
            f.variables = self.totalizer.top_id

    def bits_for(self, bits, value):
        return [b if value >> d & 1 else -b for d, b in enumerate(bits)]

    def arc(self, dest, source):
        key = dest, source
        if key not in self.arrows:
            flag = self.f.new()
            terms = self.bits_for(self.move_bits[dest], source)
            for term in terms:
                self.f.add([-flag, term])
            self.f.add([flag, *(-t for t in terms)])
            self.arrows[key] = flag
        return self.arrows[key]

    def board(self):
        return [tuple(self.f.new() for _ in range(self.bits)) for _ in range(self.n)]

    def all_labels(self, board):
        """Make the reset a bijection using one Boolean per site and glyph."""
        f = self.f
        rows = [[f.new() for _ in board] for _ in board]
        for wires, flags in zip(board, rows, strict=True):
            f.exactly_one(flags)
            for label, flag in enumerate(flags):
                for bit in self.bits_for(wires, label):
                    f.add([-flag, bit])
        for col in zip(*rows, strict=True):
            f.exactly_one(list(col))

    def add_transition(self, base, trigger):
        if self.eager:
            assert trigger == self.yes
            out = self.route.apply(base)
        else:
            out = self.board()
            self.transitions.append((trigger, base, out))
        for a, b, fixed in zip(base, out, self.fixed, strict=True):
            if trigger != self.yes:
                self.f.equal_bits(a, b, [trigger])
            self.f.equal_bits(a, b, [-fixed])
        return out

    def add_windows(self):
        f, n, packet = self.f, self.n, self.packet
        cipher, supplied = packet["ciphertext"], packet["spaces"]
        horizons = [0] * len(cipher)
        needed = defaultdict(set)
        usable = []
        for sid, unit in enumerate(self.segments):
            i, s, j, t, count = unit.span
            assert count > 0 and 0 <= s <= len(cipher[i]) - count and 0 <= t <= len(cipher[j]) - count
            flag = self.selectors[sid] if self.soft else self.yes
            edges = list(equalities([unit.span]))
            pairs = {(cipher[a][x], cipher[b][y]) for (a, x), (b, y) in edges}
            if (len({a for a, _ in pairs}) != len(pairs) or len({b for _, b in pairs}) != len(pairs)
                or any(supplied[a][x] is not None and supplied[b][y] is not None
                       and supplied[a][x] != supplied[b][y] for (a, x), (b, y) in edges)):
                f.add([-flag])
                continue
            usable.append((edges, flag))
            for a, b in edges:
                for m, clock in (a, b):
                    horizons[m] = max(horizons[m], clock + 1)
                    needed[m, clock].add(flag)
        self.kept_windows = len(usable)
        self.actions = {}
        self.states = {}
        if not usable:
            return horizons
        self.all_labels(self.root)
        cache = {}
        for m, horizon in enumerate(horizons):
            deck = self.root
            for t in range(horizon):
                known = supplied[m][t]
                trigger = self.f.new() if known is None else self.yes if known else -self.yes
                self.actions[m, t] = trigger
                if (m, t) in needed:
                    self.states[m, t] = deck
                if t + 1 == horizon:
                    break
                base = deck[1:] + deck[:1]
                if trigger == -self.yes:
                    deck = base
                else:
                    key = tuple(base), trigger
                    if key not in cache:
                        cache[key] = self.add_transition(base, trigger)
                    deck = cache[key]

        locations = {}
        for (m, t), flags in needed.items():
            on = self.yes if self.yes in flags else f.new()
            if on != self.yes:
                f.add([-on, *sorted(flags)])
                for flag in sorted(flags):
                    f.add([-flag, on])
            trigger = self.actions[m, t]
            locations[m, t] = self.observe(cipher[m][t], self.states[m, t], trigger, on)
        for edges, flag in usable:
            for a, b in edges:
                f.equal_bits(locations[a], locations[b], [-flag])
        return horizons

    def observe(self, glyph, deck, trigger, on):
        f = self.f
        if trigger == self.yes:
            for bit in self.bits_for(deck[0], glyph):
                f.add([-on, bit])
            return (self.yes, *([-self.yes] * (self.n - 1)))
        permitted = range(2, self.n - 1)
        if trigger != -self.yes:
            permitted = (0, *permitted)
        options = {p: f.new() for p in permitted}
        f.add([-on, *options.values()])
        f.cardinality(list(options.values()), 1, equals=False)
        for p, lit in options.items():
            f.add([-lit, on])
            f.add([-lit, self.bank[p]])
            f.add([-lit, trigger if p == 0 else -trigger])
            for bit in self.bits_for(deck[p], glyph):
                f.add([-lit, bit])
        return tuple(options.get(p, -self.yes) for p in range(self.n))

    def refine(self, model, move):
        for index, (trigger, base, out) in enumerate(self.transitions):
            if not model[trigger]:
                continue
            for d, s in enumerate(move):
                if d == s or all(model[x] == model[y] for x, y in zip(out[d], base[s], strict=True)):
                    continue
                sig = index, d, s
                assert sig not in self.grounded_arcs
                self.grounded_arcs.add(sig)
                self.f.equal_bits(out[d], base[s], [-trigger, -self.arc(d, s)])
                self.refinements += 1

    def find(self, assumptions, deadline):
        while (now := process_time()) < deadline:
            if self.progress is not None and now >= self.next_progress:
                self.progress(dict(cpu_calls=self.calls, refinements=self.refinements,
                                   variables=self.f.variables, clauses=self.f.clauses))
                self.next_progress = now + 60
            self.solver.conf_budget(1000)
            answer = self.solver.solve_limited(assumptions=assumptions)
            self.calls += 1
            if answer is False:
                return None
            if answer is True:
                model = bytearray([0, *(x > 0 for x in self.solver.get_model())])
                move = [decode(row, model) for row in self.move_bits]
                pre = self.refinements
                self.refine(model, move)
                if self.refinements == pre:
                    return model, move
        raise TimeoutError("solver CPU budget")

    def witness(self, solution):
        model, move = solution
        reset = [decode(row, model) for row in self.root] if self.kept_windows else list(range(self.n))
        spaces = [[int(model[abs(flag)] == (flag > 0)) if flag is not None else int(known or 0)
                   for t, known in enumerate(row) for flag in [self.actions.get((m, t))]]
                  for m, row in enumerate(self.packet["spaces"])]
        return dict(move=move, reset=reset, bank=[i for i, flag in enumerate(self.bank) if model[flag]],
                    spaces=spaces, dropped=[i for i, flag in enumerate(self.selectors) if not model[flag]])

    def block(self, move):
        """Block all reset, bank, action and routing witnesses of this move."""
        self.f.add([-self.arc(d, s) for d, s in enumerate(move) if d != s])

    def bound(self, drops):
        return [-self.totalizer.rhs[drops]] if self.totalizer and drops < len(self.selectors) else []

    def minimum(self, deadline):
        exact = self.find(self.bound(0), deadline)
        if exact is not None or not self.soft:
            return 0, exact
        low, high, best = 0, len(self.selectors), None
        while high - low > 1:
            middle = (low + high) // 2
            answer = self.find(self.bound(middle), deadline)
            if answer is None:
                low = middle
            else:
                high, best = middle, answer
        if best is None:
            best = self.find(self.bound(high), deadline)
        return high, best

    def enumerate(self, deadline, limit, replay, emit):
        status, count, optimum = "CPU_CAP", 0, None
        try:
            optimum, answer = self.minimum(deadline)
            while answer is not None:
                item = self.witness(answer)
                assert len(item["dropped"]) == optimum
                replay.verify(self.packet, item)
                emit(item)
                count += 1
                if count == limit:
                    status = "CLASS_CAP"
                    break
                self.block(item["move"])
                answer = self.find(self.bound(optimum), deadline)
            else:
                status = "EXHAUSTED"
        except TimeoutError:
            pass
        return dict(status=status, classes=count, minimum_drops=optimum, cpu_calls=self.calls,
                    refinements=self.refinements, variables=self.f.variables, clauses=self.f.clauses,
                    horizons=self.horizons, all_transitions_eager=self.eager)
