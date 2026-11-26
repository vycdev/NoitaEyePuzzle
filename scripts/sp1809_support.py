"""Project known-letter glyph paths onto post-advance move supports."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from types import SimpleNamespace

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver

from rp1598_clauses import ReturnPath, adjacent_rows, bits, initial_units, return_paths, subsume

SHORT_GAP = 5
RESET_HORIZON = 24
MENU_CAP = 8


def support_bit(n, letter, position):
    return 1 + letter * n + position


def case_from(packet):
    fields = {k: packet[k] for k in ("n", "a", "crib", "ciphertext")}
    return SimpleNamespace(**fields, readers=packet["sites"])


@dataclass
class Paths:
    clauses: list
    arcs: tuple
    short: list[ReturnPath]
    counts: dict


def extract(case):
    n = case.n
    arcs = adjacent_rows(case)
    units = initial_units(arcs, n)
    units.update(-support_bit(n, 0, site) for site in range(n))
    clauses = {frozenset((lit,)) for lit in units}
    counts = Counter()

    def clean_trace(text, phase, start, finish):
        # The 1806 frame pulls from (source + 1) % n. Thus an untouched
        # physical position decreases by one before the move at time t.
        return [support_bit(n, text[t], (phase - t - 1) % n)
                for t in range(start, finish) if text[t]]

    def require_touch(trace):
        clauses.add(frozenset(trace))

    def cannot_leave_once(trace):
        # On a common pure trajectory, leaving and rejoining both need a
        # touch on that trajectory. Repeated occurrences count separately.
        visits = Counter(trace)
        for bit, copies in visits.items():
            if copies == 1:
                clauses.add(frozenset(-bit if other == bit else other for other in visits))

    observations = []
    for text, cipher in zip(case.crib, case.ciphertext, strict=True):
        phases = [(case.readers[x] + t) % n for t, x in enumerate(text)]
        observations.append(list(zip(phases, cipher, strict=True)))
        glyph_previous = {}
        phase_previous = defaultdict(list)
        for end, (phase, glyph) in enumerate(observations[-1]):
            if (start := glyph_previous.get(glyph)) is not None:
                origin = phases[start]
                counts["returns"] += 1
                if origin != phase:
                    counts["mismatched_returns"] += 1
                    gap = end - start
                    split_points = (range(start, end + 1) if gap <= RESET_HORIZON else
                                    (start, start + gap // 4, start + gap // 2,
                                     start + 3 * gap // 4, end))
                    for split in split_points:
                        # Different untouched endpoint phases cannot meet at split.
                        require_touch(clean_trace(text, origin, start, split)
                                      + clean_trace(text, phase, split, end))
                elif end - start <= RESET_HORIZON:
                    cannot_leave_once(clean_trace(text, phase, start, end))
            for start, other in phase_previous[phase]:
                if other != glyph:
                    counts["same_phase_different_glyph"] += 1
                    require_touch(clean_trace(text, phase, start, end))
            glyph_previous[glyph] = end
            phase_previous[phase].append((end, glyph))

    for (left_text, left_reads), (right_text, right_reads) in combinations(
            zip(case.crib, observations, strict=True), 2):
        common_prefix = 0
        for left, right in zip(left_text, right_text):
            if left != right:
                break
            common_prefix += 1
        for t, (left_phase, left_glyph) in enumerate(left_reads[:RESET_HORIZON + 1]):
            for u, (right_phase, right_glyph) in enumerate(right_reads[:RESET_HORIZON + 1]):
                same_phase = left_phase == right_phase
                same_glyph = left_glyph == right_glyph
                if not (same_phase or same_glyph):
                    continue
                # The board at the end of a shared update prefix is exactly
                # the same in both messages, even though its names are unknown.
                split = min(t, u, common_prefix)
                trace = (clean_trace(left_text, left_phase, split, t)
                         + clean_trace(right_text, right_phase, split, u))
                if same_phase != same_glyph:
                    counts["cross_message_mismatches"] += 1
                    require_touch(trace)
                else:
                    counts["cross_message_matches"] += 1
                    cannot_leave_once(trace)

    windows, returns = return_paths(case)
    assert returns == counts["returns"]
    short = [window for window in windows if len(window.letters) <= SHORT_GAP]
    counts["distinct_short_paths"] = len(short)
    return Paths(subsume(clauses), arcs, short, dict(counts))


class SupportSAT:
    """Use only support bits and independent short-return position witnesses."""

    def __init__(self, case, paths, width, *, exact_width=False):
        self.n = case.n
        self.a = case.a
        self.width = width
        self.ids = IDPool(start_from=case.n * case.a + 1)
        self.sat = Solver(name="cadical195", bootstrap_with=paths.clauses)
        self.solve_calls = 0
        active = Counter(x for text in case.crib for x in text[:-1])
        self.used = sorted(active, key=lambda x: (-active[x], x))
        self.frequencies = dict(active)
        self.bounds = {}
        variables = []
        for letter in self.used:
            row = self.row(letter)
            variables.extend(row)
            self.cardinality(row, width)
            # A permutation may move no cards, or at least two cards.
            for lit in row:
                self.sat.add_clause([-lit, *(other for other in row if other != lit)])
            if exact_width and letter:
                self.cardinality([-lit for lit in row], self.n - width)
        for window in paths.short:
            self.route(window, paths.arcs)
        self.sat.set_phases([-lit for lit in variables])

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.sat.delete()

    def row(self, letter):
        begin = support_bit(self.n, letter, 0)
        return list(range(begin, begin + self.n))

    def cardinality(self, literals, bound, gate=None):
        encoded = CardEnc.atmost(literals, bound, vpool=self.ids, encoding=EncType.seqcounter)
        if gate is None:
            self.sat.append_formula(encoded.clauses)
        else:
            self.sat.append_formula([[-gate, *clause] for clause in encoded.clauses])

    def route(self, window, arcs):
        # Work in post-advance coordinates for each edge. A fixed point
        # requires an untouched position, and a jump requires two touched
        # endpoints. The allowed arc masks contain all adjacent-read facts.
        layer = [{p: self.ids.id() for p in bits(mask)} for mask in window.sites]
        for positions in layer:
            choices = list(positions.values())
            self.sat.add_clause(choices)
            self.cardinality(choices, 1)
        for t, letter in enumerate(window.letters):
            sources = {(p - 1) % self.n: lit for p, lit in layer[t].items()}
            targets = layer[t + 1]
            for source, lit in sources.items():
                on = support_bit(self.n, letter, source)
                fixed = targets.get(source)
                self.sat.add_clause([-lit, on] if fixed is None else [-lit, on, fixed])
                if fixed is not None:
                    self.sat.add_clause([-lit, -on, -fixed])
                for dest, target in targets.items():
                    if not (arcs[letter][source] >> dest) & 1:
                        self.sat.add_clause([-lit, -target])
            for dest, lit in targets.items():
                on = support_bit(self.n, letter, dest)
                fixed = sources.get(dest)
                self.sat.add_clause([-lit, on] if fixed is None else [-lit, on, fixed])

    def solve(self, assumptions=()):
        self.solve_calls += 1
        return self.sat.solve(list(assumptions))

    def model(self):
        return set(self.sat.get_model())

    def at_most(self, letter, size):
        if size == self.width:
            return []
        key = letter, size
        if key not in self.bounds:
            gate = self.bounds[key] = self.ids.id()
            self.cardinality(self.row(letter), size, gate=gate)
        return [self.bounds[key]]

    def menu(self, letter, minimum=0, cap=MENU_CAP):
        row = self.row(letter)
        if letter == 0:
            return dict(candidates=[[]], complete=True)
        gate = self.ids.id()
        candidates = []
        for size in range(minimum, self.width + 1):
            if size == 1:
                continue
            assumptions = [gate, *self.at_most(letter, size)]
            while len(candidates) < cap and self.solve(assumptions):
                model = self.model()
                candidates.append([p for p, bit in enumerate(row) if bit in model])
                self.sat.add_clause([-gate, *(-bit if bit in model else bit for bit in row)])
            if len(candidates) == cap:
                break
        complete = len(candidates) < cap or not self.solve([gate])
        self.sat.add_clause([-gate])
        return dict(candidates=candidates, complete=complete)

    def forced(self):
        """Keep eliminating signed bits until no feasible model can change one."""
        assert self.solve()
        model = self.model()
        candidates = {bit if bit in model else -bit for x in self.used for bit in self.row(x)}
        gate = self.ids.id()
        while candidates:
            self.sat.add_clause([-gate, *(-lit for lit in sorted(candidates))])
            if not self.solve([gate]):
                break
            candidates.intersection_update(self.model())
        self.sat.add_clause([-gate])
        return candidates


def signature(rows, n):
    return {support_bit(n, x, p) * (1 if p != source else -1)
            for x, row in enumerate(rows) for p, source in enumerate(row)}
