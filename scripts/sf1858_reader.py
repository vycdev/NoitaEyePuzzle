"""Exact W4 reader with independent SAT assumptions for reader locations."""

from collections import Counter
from contextlib import contextmanager
from time import process_time

from cg1426_pool import MeteredFormula
from cw1656_worker import timed_solver
from fs1808_paths import conjunction
from fs1811_repair import prefix, solve
from ft1578_runtime import awake
from jl1778_outer import reset_contradiction
from sc1409_replay_sat import TRUE, FALSE
from sp1788_paths import pairs
from sw1853_reader import Paths, certify, complete, discrepancies, move_shape, requirements
from wt1694_solver import solver_for

TOUCH_HOPS = 12
EAGER_HOPS = 12


class SitePaths(Paths):
    """The original exact path encoding with redundant first/last-touch clauses."""

    def __init__(self, formula, packet, menus):
        super().__init__(formula, packet, menus)
        self.support_guards = {}
        for move in self.moves:
            if move.fixed is not None:
                positions, _ = move_shape(move.fixed)
                for p in range(self.n):
                    self.support_guards[move, p] = TRUE if p in positions else FALSE
                continue
            for p in range(self.n):
                flags = [conjunction(formula, (active, endpoints[p]))
                         for active, endpoints in zip(move.active, move.support, strict=True)]
                self.support_guards[move, p] = -conjunction(formula, [-lit for lit in flags])

    def touch(self, x, y, t, u, hops):
        # In the reset frame, the first touch must hit the starting position.
        # Reversing the same walk gives the identical implication at its end.
        for a, b, at, end in ((x, y, t, u), (y, x, u, t)):
            for site, selected in self.sites[a].items():
                card = (site + at) % self.n
                same = self.sites[b].get((card - end) % self.n, FALSE)
                supports = set(self.support_guards[self.moves[row], (card - clock) % self.n]
                               for row, clock, _ in hops)
                self.formula.add(-selected, same, *sorted(supports - {FALSE}))


def initial_paths(paths, supplied, required, check_time):
    projected = set()

    def add_touch(x, y, t, u, hops):
        if 1 <= len(hops) <= TOUCH_HOPS:
            n = paths.n
            tag = (x, y, t % n, u % n, tuple((row, clock % n, sign) for row, clock, sign in hops))
            if tag not in projected:
                projected.add(tag)
                paths.touch(*tag)

    for index, (x, y, t, u, equal, _, hops) in enumerate(pairs(supplied)):
        if index % 1024 == 0:
            check_time()
        if len(hops) <= 1 or equal and len(hops) <= 4:
            paths.relation((x, y, t, u, hops), equal)
        if equal:
            add_touch(x, y, t, u, hops)
    for cost, route, *_ in required:
        if cost > EAGER_HOPS:
            break
        paths.relation(route, True)
        if route[3] is not None:
            add_touch(*route)
    paths.counters['touch'] = len(projected)


class Reader:
    def __init__(self, packet, menus, solver, timer, end, cpu_end):
        self.packet = packet
        self.supplied = prefix(packet)
        assert all(all(x is None for x in body[len(known):])
                   for body, known in zip(packet['crib'], self.supplied['crib'], strict=True))
        self.solver, self.timer, self.end = solver, timer, end
        self.formula = MeteredFormula(solver)
        self.paths = SitePaths(self.formula, packet, menus)
        self.required = requirements(self.supplied)

        def check_time():
            if process_time() >= cpu_end or awake() >= end:
                raise TimeoutError

        initial_paths(self.paths, self.supplied, self.required, check_time)
        check_time()

    def pins(self, layout):
        return {choices[site]: (letter, site) for letter, (choices, site) in
                enumerate(zip(self.paths.sites, layout, strict=True)) if choices[site] != TRUE}

    def run(self, layout, cpu_end):
        pins = self.pins(layout)
        self.solver.set_phases(list(pins))
        counts = Counter()
        while True:
            answer = solve(self.solver, self.timer, list(pins), self.end, cpu_end)
            counts['calls'] += 1
            if answer is None:
                return dict(status='CPU_CAP', **counts)
            if answer is False:
                core = self.solver.get_core() or []
                assert len(core) == len(set(core)) and set(core) <= pins.keys()
                return dict(status='UNSAT_PENDING_REPLAY', core=sorted(pins[lit] for lit in core), **counts)
            key, signature = self.paths.key(self.solver.get_model())
            counts['models'] += 1
            added = discrepancies(self.paths, self.supplied, key, self.required)
            counts['refinements'] += added
            if added:
                continue
            if found := complete(self.packet, key):
                return dict(status='LEGAL_KEY', key=found, replay=certify(self.packet, found), **counts)
            counts['suffix_blocks'] += 1
            self.formula.add(*(-lit for lit in signature))

    def check_core(self, result, cpu_end):
        assert result['status'] == 'UNSAT_PENDING_REPLAY'
        assumptions = [self.paths.sites[letter][site] for letter, site in result['core']]
        # Solve again with only the reported assumptions, before adding a nogood.
        begin = process_time()
        confirmed = solve(self.solver, self.timer, assumptions, self.end, cpu_end)
        assert confirmed is not True, (result, confirmed)
        result.update(status='UNSAT' if confirmed is False else 'CORE_REPLAY_CAP',
                      core_replay_cpu_seconds=round(process_time() - begin, 6),
                      core_replayed=confirmed is False)
        if confirmed is None:
            result.pop('core')
        return confirmed is False

    def learn_core(self, core):
        self.formula.add(*(-self.paths.sites[letter][site] for letter, site in core))

    def explain(self):
        return dict(formula=self.formula.counts(), paths=dict(self.paths.counters),
                    sat_stats=self.solver.accum_stats())


@contextmanager
def open_reader(packet, menus, end, cpu_end, bridge):
    with solver_for('stock') as solver, timed_solver(solver, bridge) as (timer, _):
        yield Reader(packet, menus, solver, timer, end, cpu_end)


def full_menus(packet, anchor):
    return [[0] if letter == anchor else list(range(packet['n'])) for letter in range(packet['a'])]


def solve_layout(packet, layout, anchor, end, budget, bridge):
    start = process_time()
    cpu_end = start + budget
    if proof := reset_contradiction(prefix(packet)):
        return dict(status='PROVED_KEYLESS_AT_RESET', proof=proof, cpu_seconds=process_time() - start)
    try:
        with open_reader(packet, full_menus(packet, anchor), end, cpu_end, bridge) as reader:
            built = process_time()
            result = reader.run(layout, cpu_end)
            finished = process_time()
            if finished > cpu_end and result['status'] == 'LEGAL_KEY':
                result = dict(status='LATE_WITNESS', late_witness=True)
            if result['status'] == 'UNSAT_PENDING_REPLAY':
                # Replay is separately charged so the oracle timing measures the first verdict.
                reader.check_core(result, process_time() + 10)
            return result | reader.explain() | dict(
                build_cpu_seconds=round(built - start, 6),
                cpu_seconds=round(finished - start, 6),
                total_cpu_seconds=round(process_time() - start, 6))
    except TimeoutError:
        return dict(status='CPU_CAP_BUILD', cpu_seconds=round(process_time() - start, 6))
