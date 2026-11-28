"""A SAT model for the supplied-move Separator card puzzle."""

from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
from math import ceil
from struct import pack
from time import process_time

from pysat.card import CardEnc, EncType
from pysat.engines import Propagator
from pysat.solvers import Cadical195

from ft1578_runtime import awake
from fs1883_geometry import forks
from pc2016_phase import certificates, pairs
from wb2008_model import replay


EAGER_GAP = 4
PROMOTE_AT = 12
CONFLICT_BATCH = 1000


@dataclass(frozen=True)
class Arc:
    source: tuple
    target: tuple
    flags: tuple


class FixedFlags(Propagator):
    """Observe CaDiCaL's permanent assignments to the measured stretch bits."""

    def __init__(self):
        super().__init__()
        self.fixed = {}

    def on_assignment(self, lit, fixed=False):
        if fixed:
            assert self.fixed.setdefault(abs(lit), lit) == lit

    def on_new_level(self):
        pass

    def on_backtrack(self, to):
        pass

    def check_model(self, model):
        return True

    def decide(self):
        return 0

    def propagate(self):
        return []

    def provide_reason(self, lit):
        raise AssertionError(lit)

    def has_clause(self):
        return False

    def add_clause(self):
        raise AssertionError("observer does not generate clauses")


def inverse(row):
    return [row.index(i) for i in range(len(row))]


def indices(rows):
    prefix = {}
    for t in range(max(map(len, rows))):
        for i, row in enumerate(rows):
            if t < len(row):
                prefix[i, t] = (t, tuple(row[:t + 1]))
    return prefix


def copy_edges(windows):
    return sorted({((i, a + k), (j, b + k))
                   for i, a, j, b, width in windows for k in range(width)})


def charts_possible(rows, windows):
    for i, a, j, b, width in windows:
        chart = set(zip(rows[i][a:a + width], rows[j][b:b + width], strict=True))
        if len(chart) != len({x for x, _ in chart}) or len(chart) != len({y for _, y in chart}):
            return False
    return True


def equivalent_clause(first, second):
    if first != second:
        yield [-first, second]
        yield [first, -second]


def exactly_one(values):
    yield list(values)
    yield from ([-a, -b] for a, b in combinations(values, 2))


class PuzzleSAT:
    def __init__(self, packet, ties_phase, limit):
        self.packet = packet
        self.limit = limit
        self.use_ties = ties_phase
        self.rows, self.move = packet["ciphertext"], packet["move"]
        self.n, self.size = len(self.move), packet["readers"]
        self.forward = inverse(self.move)
        self.windows = packet["windows"] if ties_phase else []
        self.edges = copy_edges(self.windows)
        self.serial = 0
        self.solver = Cadical195()
        self.solver.configure({"lucky": 0})
        self.fixed = FixedFlags()
        self.solver.connect_propagator(self.fixed)
        self.deck = self.matrix(self.n)
        self.sep = self.variables(self.n)
        self.bank = self.variables(self.n)
        prefixes = indices(self.rows)
        symbols = dict.fromkeys(prefixes.values())
        self.flag = self.variables(len(symbols))
        flag_for = dict(zip(symbols, self.flag, strict=True))
        self.flags = {cell: flag_for[prefix] for cell, prefix in prefixes.items()}
        self.stretch = sorted({self.flags[i, t] for i, cut in enumerate(packet["cuts"])
                               for t in range(cut)})
        self.stretch_set = set(self.stretch)
        for bit in self.stretch:
            self.solver.observe(bit)
        roots = {cell: cell for cell in self.flags}

        def root(cell):
            while roots[cell] != cell:
                cell = roots[cell]
            return cell

        seen = {}
        for cell, prefix in prefixes.items():
            first = seen.setdefault(prefix, cell)
            roots[cell] = first
        for a, b in self.edges:
            roots[root(b)] = root(a)
        representatives = {cell: root(cell) for cell in self.flags}
        groups = dict(zip(dict.fromkeys(representatives.values()),
                          self.matrix(len(set(representatives.values()))), strict=True))
        self.site = {cell: groups[r] for cell, r in representatives.items()}

        self.add_one(self.sep)
        for row in self.deck:
            self.add_one(row)
        for column in zip(*self.deck, strict=True):
            self.add_one(column)
        for p in range(self.n):
            self.add([[-self.bank[p], -self.bank[(p + 1) % self.n]],
                      [-self.sep[p], self.bank[p]],
                      [-self.sep[p], -self.bank[self.forward[(p - 1) % self.n]]]])
        cardinality = CardEnc.equals(self.bank, bound=self.size, top_id=self.serial,
                                     encoding=EncType.seqcounter)
        self.serial = max(self.serial, cardinality.nv)
        self.add(cardinality.clauses)

        # Window readers are one-hot vectors shared directly between the endpoints.
        # Their space decisions are explicitly equated as well.
        for row in groups.values():
            self.add_one(row)
            self.add([-site, bank] for site, bank in zip(row, self.bank, strict=True))
        for row, bit in dict.fromkeys((self.site[c], self.flags[c]) for c in self.flags):
            for at, sep in zip(row, self.sep, strict=True):
                self.add([[-at, -sep, bit], [-at, -bit, sep]])
        for a, b in self.edges:
            self.add(equivalent_clause(self.flags[a], self.flags[b]))
        if not charts_possible(self.rows, self.windows):
            self.solver.add_clause([])

        self.phase_clauses = self.add_phase() if ties_phase else 0
        self.arcs = self.make_arcs()
        self.promoted = set()
        self.misses = Counter()
        self.mux_cache = {}
        for arc in self.arcs:
            self.check_limit()
            if len(arc.flags) <= EAGER_GAP:
                self.promote(arc)
        self.eager = len(self.promoted)
        self.hard_vars = self.serial
        self.hard_clauses = self.solver.nof_clauses()

    def check_limit(self):
        if awake() >= self.limit:
            raise TimeoutError("awake deadline")

    def variables(self, count):
        old = self.serial
        self.serial += count
        return tuple(range(old + 1, self.serial + 1))

    def matrix(self, rows):
        return [self.variables(self.n) for _ in range(rows)]

    def add(self, clauses):
        self.solver.append_formula(clauses)

    def add_one(self, row):
        if len(row) <= 12:
            self.add(exactly_one(row))
            return
        self.solver.add_clause(list(row))
        card = CardEnc.atmost(row, bound=1, top_id=self.serial, encoding=EncType.seqcounter)
        self.serial = card.nv
        self.add(card.clauses)

    def add_phase(self):
        pending = certificates(self.rows, pairs(list(map(len, self.rows)), forks(self.rows), self.n))
        xor = {}
        for item in pending:
            (i, a), (j, b) = item.pair.early, item.pair.late
            clause = list(dict.fromkeys(self.flags[j, t] for t in range(a, b)))
            if i != j:
                for t in range(a):
                    x, y = sorted((self.flags[i, t], self.flags[j, t]))
                    if x == y:
                        continue
                    if (x, y) not in xor:
                        d, = self.variables(1)
                        self.add([[-x, -y, -d], [x, y, -d], [-x, y, d], [x, -y, d]])
                        xor[x, y] = d
                    clause.append(xor[x, y])
            self.solver.add_clause(list(dict.fromkeys(clause)))
        return len(pending)

    def make_arcs(self):
        arcs = {}
        for i, body in enumerate(self.rows):
            last = {}
            flags = [self.flags[i, t] for t in range(len(body))]
            for t, glyph in enumerate(body):
                previous = last.get(glyph)
                start = previous if previous is not None else 0
                source = self.deck[glyph] if previous is None else self.site[i, start]
                target = self.site[i, t]
                arcs[Arc(source, target, tuple(flags[start:t]))] = None
                last[glyph] = t
        return tuple(arcs)

    def promote(self, arc):
        """Post its exact sparse trajectory, allocating a variable only at a mux."""
        # In rotating phase coordinates a non-space step leaves a literal unchanged.
        n = self.n
        phase = list(arc.source)
        for step, flag in enumerate(arc.flags):
            previous = phase
            phase = previous.copy()
            for after, before in enumerate(self.move):
                if before == after:
                    continue
                # p + step is invariant across the unconditional rotate.
                dst, src = (after + step + 1) % n, (before + step + 1) % n
                ordinary, space = previous[dst], previous[src]
                if ordinary == space:
                    continue
                common = (flag, ordinary, space)
                result = self.mux_cache.get(common)
                if result is None:
                    result, = self.variables(1)
                    self.add([[-flag, -space, result], [-flag, space, -result],
                              [flag, -ordinary, result], [flag, ordinary, -result]])
                    self.mux_cache[common] = result
                phase[dst] = result
        for position, target in enumerate(arc.target):
            self.add(equivalent_clause(phase[(position + len(arc.flags)) % n], target))
        self.promoted.add(arc)

    def trajectory(self, position, flags, positive, backwards=False):
        causes = []
        n = self.n
        steps = reversed(flags) if backwards else flags
        for bit in steps:
            normal = (position + 1) % n if backwards else (position - 1) % n
            moved = (self.move[position] + 1) % n if backwards else self.forward[normal]
            position = normal
            if normal != moved:
                if bit in positive:
                    position = moved
                    causes.append(-bit)
                else:
                    causes.append(bit)
        return position, causes

    def clauses(self, positive):
        found = {}
        positions = {}
        for arc in self.arcs:
            if arc in self.promoted:
                continue
            for row in (arc.source, arc.target):
                if row not in positions:
                    positions[row] = self.selected(row, positive)
            p, q = positions[arc.source], positions[arc.target]
            target, causes = self.trajectory(p, arc.flags, positive)
            if target == q:
                continue
            origin, reverse = self.trajectory(q, arc.flags, positive, backwards=True)
            assert origin != p
            forward = tuple(dict.fromkeys([-arc.source[p], *causes, arc.target[target]]))
            backward = tuple(dict.fromkeys([-arc.target[q], *reverse, arc.source[origin]]))
            clause = min((forward, backward), key=len)
            assert not any(lit in positive if lit > 0 else -lit not in positive for lit in clause)
            found.setdefault(clause, None)
            self.misses[arc] += 1
        return found

    @staticmethod
    def selected(row, positive):
        return next(p for p, literal in enumerate(row) if literal in positive)

    def witness(self, positive):
        deck = [None] * self.n
        for glyph, row in enumerate(self.deck):
            deck[self.selected(row, positive)] = glyph
        space = self.selected(self.sep, positive)
        schedule = [[int(self.flags[i, t] in positive) for t in range(len(row))]
                    for i, row in enumerate(self.rows)]
        key = replay(self.rows, deck, self.move, space, schedule, self.size)
        assert key is not None, "SAT model failed independent physical replay"
        trace, bank = key
        assert all(trace[i][t] == self.selected(self.site[i, t], positive)
                   for i, row in enumerate(self.rows) for t in range(len(row)))
        assert all(trace[i][s] == trace[j][t] for (i, s), (j, t) in self.edges)
        return dict(deck=deck, space_site=space, schedule=schedule, bank=bank, trace=trace)

    def true_literals(self, deck, space, trace):
        """Primary literals of an independently replayed key, without SAT auxiliaries."""
        actual = {self.sep[space]}
        for position, glyph in enumerate(deck):
            actual.add(self.deck[glyph][position])
        for i, body in enumerate(trace):
            for t, pos in enumerate(body):
                actual.add(self.site[i, t][pos])
                if pos == space:
                    actual.add(self.flags[i, t])
        return actual

    def search(self, cpu_start, budget, *, callback=None, enumerate_all=False, progress=None):
        histogram = Counter()
        digest = sha256()
        models = 0
        solutions = []
        samples = []
        offsets = [0, 1, 10, 30, 60, *range(120, 1141, 60)]
        offsets = [offset for offset in offsets if offset < budget]
        offsets.append(budget)

        def sample():
            cpu = process_time() - cpu_start
            while len(samples) < len(offsets) and cpu >= offsets[len(samples)]:
                samples.append(dict(target_cpu_s=offsets[len(samples)], cpu_s=round(cpu, 5),
                                    fixed=len(self.fixed.fixed.keys() & self.stretch_set),
                                    theory_clauses=sum(histogram.values()), models=models))
                if progress:
                    progress(samples[-1])

        status = "CPU_CAP"
        while process_time() - cpu_start < budget and awake() < self.limit:
            self.solver.conf_budget(CONFLICT_BATCH)
            result = self.solver.solve_limited()
            sample()
            if result is False:
                status = "ENUMERATED" if enumerate_all else "UNSAT"
                break
            if result is not True:
                continue
            positive = {lit for lit in self.solver.get_model() if lit > 0}
            models += 1
            explanations = self.clauses(positive)
            if not explanations:
                solutions.append(self.witness(positive))
                if not enumerate_all:
                    status = "SAT"
                    break
                # Ignore unused reader completions and other auxiliary choices.
                key = solutions[-1]
                self.solver.add_clause([-self.sep[key["space_site"]],
                                        *(-self.deck[g][p] for p, g in enumerate(key["deck"]))])
                continue
            for clause in explanations:
                histogram[len(clause)] += 1
                raw = pack(f"<{len(clause) + 1}i", len(clause), *clause)
                digest.update(raw)
                if callback:
                    callback(clause, raw)
                self.solver.add_clause(clause)
            for arc in self.arcs:
                if arc not in self.promoted and self.misses[arc] >= PROMOTE_AT:
                    self.promote(arc)
            sample()
        if awake() >= self.limit and status == "CPU_CAP":
            status = "AWAKE_CAP"
        sample()
        return dict(status=status, cpu_s=round(process_time() - cpu_start, 6),
                    solutions=solutions, candidate_models=models, samples=samples,
                    stretch_decisions=len(self.stretch),
                    root_fixed=len(self.fixed.fixed.keys() & self.stretch_set),
                    root_fixed_literals=sorted(self.fixed.fixed.values(), key=abs),
                    arcs=len(self.arcs), eager_arcs=self.eager, compiled_arcs=len(self.promoted),
                    initial_variables=self.hard_vars, initial_solver_clauses=self.hard_clauses,
                    phase_clauses=self.phase_clauses, tied_cells=len(self.edges),
                    replay_clauses=sum(histogram.values()), clause_histogram=dict(sorted(histogram.items())),
                    clause_median=percentile(histogram, .5), clause_p90=percentile(histogram, .9),
                    clause_sha256=digest.hexdigest(), sat_stats=self.solver.accum_stats())

    def close(self):
        self.solver.delete()


def percentile(histogram, portion):
    count = sum(histogram.values())
    if not count:
        return None
    rank = ceil(count * portion)
    for length, freq in sorted(histogram.items()):
        rank -= freq
        if rank <= 0:
            return length
    raise AssertionError(rank)
