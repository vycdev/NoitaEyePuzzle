"""One shared reset, unit advance and space permutation for all opening paths."""

from itertools import combinations, pairwise
from time import process_time

from pysat.solvers import Solver

from cp2106_model import Formula, Transport


class BudgetReached(Exception):
    pass


class Budget:
    def __init__(self, cpu, awake_end, awake):
        self.start = process_time()
        self.stop = self.start + cpu
        self.awake_end = awake_end
        self.awake = awake

    def check(self):
        if self.awake() >= self.awake_end:
            raise BudgetReached("AWAKE")
        if process_time() >= self.stop:
            raise BudgetReached("CPU")

    def used(self):
        return process_time() - self.start


class OnlineFormula(Formula):
    """The same SAT clauses as the checked transport model, kept in memory."""

    def __init__(self, solver, check):
        self.solver = solver
        self.check = check
        self.variables = self.clauses = 0
        self.true = self.new()
        self.add([self.true])

    def add(self, clause):
        self.solver.add_clause(clause)
        self.clauses += 1
        if self.clauses % 2048 == 0:
            self.check()


class SharedOpening(Transport):
    """Open crib with exact transport added incrementally when replay needs it."""

    def __init__(self, tree, glyphs, n, readers, sizes, word_class, sat, check):
        self.f = f = OnlineFormula(sat, check)
        self.sat, self.check = sat, check
        self.tree = tree
        self.n = n
        self.space = readers - 1
        self.sizes = sizes
        self.word_class = word_class
        self.bits = (n - 1).bit_length()
        self.glyphs = glyphs
        self.nodes = list(zip(tree.parents, glyphs, (d - 1 for d in tree.depths), strict=True))
        self.paths = tree.paths
        self.labels = {}
        self.previous, self.hits = [], []
        self.histories = [(None, 0, f.true)]
        self.positions, self.touch, self.equal_sites = {}, {}, {}
        self.anchors, self.extra, self.transits = set(), [], 0

        self.bank = f.row(n)
        f.add([self.bank[0]])
        f.count(self.bank, readers, exact=True)
        for p in range(n):
            f.add([-self.bank[p], -self.bank[(p + 1) % n]])

        self.forward = self.permutation()
        self.fixed = [row[p] for p, row in enumerate(self.forward)]
        low, high = sizes
        if high < n:
            f.count([-v for v in self.fixed], high)
        if low:
            f.count(self.fixed, n - low)
        for p in range(n):
            f.add([-self.forward[n - 1][p], -self.bank[p]])
        self.forward_bits = [self.binary(row) for row in self.forward]
        self.reset = self.permutation()

        outgoing = []
        for parent, _, t in self.nodes:
            board = outgoing[parent] if parent >= 0 else 0
            self.previous.append(board)
            row = f.row(n)
            f.one(row)
            for hit, enabled in zip(row, self.bank, strict=True):
                f.add([-hit, enabled])
            self.hits.append(row)
            outgoing.append(len(self.histories))
            self.histories.append((board, t + 1, row[0]))
        self.is_space = [row[0] for row in self.hits]
        self.hit_bits = [self.binary(row) for row in self.hits]
        self.word_rules()
        self.add_pair_rules()
        # Earliest anchors share very short histories and rule out a reset
        # that independently selects a different card for each opening.
        for i, (_, _, clock) in enumerate(self.nodes):
            if clock < 3:
                self.anchor(i)

    def permutation(self):
        table = [self.f.row(self.n) for _ in range(self.n)]
        for row in table:
            self.f.one(row)
        for column in zip(*table, strict=True):
            self.f.one(list(column))
        return table

    def word_rules(self):
        f = self.f
        if self.word_class is None:
            return
        limit, minimum_spaces = self.word_class
        for path in self.paths:
            row = [self.is_space[i] for i in path]
            f.add([-row[0]])
            for a, b in pairwise(row):
                f.add([-a, -b])
            for start in range(len(row) - limit):
                f.add(row[start:start + limit + 1])
            if minimum_spaces > len(row):
                f.add([])
            elif minimum_spaces:
                f.count([-v for v in row], len(row) - minimum_spaces)

    def add_pair_rules(self):
        # Strip the common path: any change relative to a clean coordinate
        # must take place on one of the remaining branches.
        paths = [(*ancestors, i) for i, ancestors in enumerate(self.tree.ancestry)]
        for i, j in combinations(range(len(paths)), 2):
            _, g, t = self.nodes[i]
            _, h, u = self.nodes[j]
            left, right = paths[i], paths[j]
            shared = 0
            while shared < min(len(left), len(right)) - 1 and left[shared] == right[shared]:
                shared += 1
            events = (*left[shared:-1], *right[shared:-1])
            gates = [self.is_space[k] for k in events]
            if g == h and abs(t - u) == 1:
                # Without a touch these two reads would occupy adjacent sites
                # of the same no-adjacent reader bank.
                self.f.add(gates)
            if (g == h) != (t == u):
                # Two space reads use the same site. A clean pair can share a
                # glyph exactly when its clocks are equal.
                self.f.add([-self.is_space[i], -self.is_space[j], *gates])
            if g == h or len(events) <= 4:
                self.relation(i, j, events)
        self.check()

    def equality(self, left, right):
        pair = (left, right)
        if pair in self.equal_sites:
            return self.equal_sites[pair]
        f = self.f
        differences = []
        for a, b in zip(self.hit_bits[left], self.hit_bits[right], strict=True):
            d = f.new()
            f.add([-a, -b, -d])
            f.add([a, b, -d])
            f.add([-a, b, d])
            f.add([a, -b, d])
            differences.append(d)
        same = f.new()
        f.add([same, *differences])
        for d in differences:
            f.add([-same, -d])
        self.equal_sites[pair] = same
        return same

    def pattern_assumptions(self, pattern):
        first = {}
        assumptions = []
        for i, label in enumerate(pattern):
            if label == self.space:
                assumptions.append(self.is_space[i])
            else:
                assumptions.append(-self.is_space[i])
                if label in first:
                    assumptions.append(self.equality(first[label], i))
                else:
                    assumptions.extend(-self.equality(j, i) for j in first.values())
                    first[label] = i
        return assumptions

    def key_assumptions(self, q, pull, readers):
        assert len(readers) == self.space + 1 and readers[-1] == 0
        occupied = set(readers)
        return ([self.reset[g][p] for p, g in enumerate(q)]
                + [self.forward[p][dst] for dst, p in enumerate(pull)]
                + [v if p in occupied else -v for p, v in enumerate(self.bank)])

    def inspect_opening(self, assignment):
        """Check a SAT assignment by physically advancing and moving each deck."""
        yes = set(a for a in assignment if a > 0)
        n = self.n
        reset, pull = [-1] * n, [-1] * n
        for g, row in enumerate(self.reset):
            reset[self.selected(row, yes)] = g
        for p, row in enumerate(self.forward):
            pull[self.selected(row, yes)] = p
        sites = [p for p in range(1, n) if self.bank[p] in yes] + [0]
        assert sorted(reset) == sorted(pull) == list(range(n))
        assert sum(p != q for p, q in enumerate(pull)) in range(self.sizes[0], self.sizes[1] + 1)
        assert len(sites) == self.space + 1
        occupied = set(sites)
        assert all((p + 1) % n not in occupied and pull[p] != n - 1 for p in sites)

        readings = [self.selected(row, yes) for row in self.hits]
        boards, bad = [], []
        first_bad = len(self.nodes)
        for i, ((parent, g, _), p) in enumerate(zip(self.nodes, readings, strict=True)):
            deck = reset if parent == -1 else boards[parent]
            if deck[p] != g:
                assert i not in self.anchors
                bad.append(i)
                first_bad = min(first_bad, i)
            advance = deck[1:] + deck[:1]
            boards.append([advance[q] for q in pull] if p == 0 else advance)
        if bad:
            return None, bad, first_bad

        name = {position: letter for letter, position in enumerate(sites)}
        pattern = [name[p] for p in readings]
        return dict(reset=reset, pull=pull, sites=sites, pattern=pattern), [], len(self.nodes)

    def solve(self, assumptions=(), local_stop=None, telemetry=None):
        """Return True only after physical replay and False only for SAT exhaustion."""
        while True:
            self.check()
            if local_stop is not None and process_time() >= local_stop:
                return None, None
            self.sat.conf_budget(256)
            status = self.sat.solve_limited(assumptions=list(assumptions))
            self.check()
            if status is None:
                continue
            if not status:
                return False, None
            witness, bad, depth = self.inspect_opening(self.sat.get_model())
            if telemetry is not None:
                telemetry["replays"] += 1
                telemetry["deepest_replayed_cells"] = max(telemetry["deepest_replayed_cells"], depth)
            if witness is not None:
                return True, witness
            for i in bad[:12]:
                self.refine(i)

    def shape(self):
        return super().shape() | dict(**self.sat.accum_stats())


def new_solver():
    sat = Solver(name="cadical195")
    sat.configure({"elim": 0})
    return sat
