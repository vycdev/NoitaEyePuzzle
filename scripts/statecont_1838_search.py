"""Cooperative checkpoints for the c97c7f58c letter-unit reader.

The original finite release rule and the two exact encodings are reused.
The native arena is written only between solve_limited calls when no callback
or native stack is live. Python records preserve the release and query cursor.
"""
from collections import Counter
from itertools import combinations
from math import fsum, log2
from time import process_time
from types import SimpleNamespace

from cg1426_pool import MeteredFormula
from cw1656_worker import timed_solver
from fs1795_reader import SiteReader, certify
from fs1811_repair import CardPaths, conflicts, prefix, read_key, reset_groups, selected_key
from fs1813_conflicts import connect_returns, set_phases
from fs1817_reader import rank_units, select_release, short_scores
from ft1578_runtime import ROOT, awake, free_disk, pin, verify
from jl1778_outer import reset_contradiction
from sp1788_paths import observations
from statecont_1838_native import KeptSolver


def closed_mass(cores, allowed_groups, oracle_active=None):
    """Exact union mass of forbidden active-pin sets under fair pin toggles."""
    if oracle_active is not None:
        return float(any(set(core) <= oracle_active for core in cores))
    minimal = []
    for core in sorted({frozenset(row) for row in cores}, key=lambda row: (len(row), sorted(row))):
        assert core <= allowed_groups
        if not any(old <= core for old in minimal):
            minimal.append(core)
    return fsum((-1 if count % 2 == 0 else 1) * 2.0 ** -len(frozenset.union(*subset))
                for count in range(1, len(minimal) + 1)
                for subset in combinations(minimal, count))


def projection(pool, full=False):
    result = SimpleNamespace(n=pool.n, rows=pool.rows, sites=pool.sites)
    if full:
        result.names = SimpleNamespace(forward=pool.names.forward)
        result.paths = pool.paths
    return result


def physical_domains(pool):
    return tuple(tuple(row.values()) for row in [
        *pool.sites, *(endpoint.guards for row in pool.rows for endpoint in row),
        *pool.names.forward,
    ] if len(row) > 1)


def root_exclusions(solver, domains):
    fixed = solver.fixed_values
    return [[literal for literal in domain if fixed(literal) < 0] for domain in domains]


def exclusion_fraction(initial, seen, sizes):
    initial_entropy = fsum(log2(max(1, size - before)) for size, before in zip(sizes, initial, strict=True))
    if initial_entropy == 0:
        return 0.0
    surviving_entropy = fsum(log2(max(1, size - len(excluded)))
                             for size, excluded in zip(sizes, seen, strict=True))
    return max(0.0, min(1.0, 1 - surviving_entropy / initial_entropy))


class Reader:
    def __init__(self, data):
        self.data = data
        self.packet, self.menus, self.proposal, self.rule = (
            data[k] for k in ('packet', 'menus', 'proposal', 'rule'))
        self.supplied = prefix(self.packet)
        self.sample = observations(self.supplied)
        self.counts = Counter(x for body in self.supplied['crib'] for x in body)
        fixed = set(dict(self.packet['moves'])) | {0}
        n = self.packet['a']
        self.pins = {x: ('move', x, self.proposal['T'][x]) for x in range(n)
                     if x not in fixed and self.counts[x] >= self.rule['frequent_emissions']}
        self.pins.update({n+x: ('site', x, site) for x, site in data.get('settled', [])})
        self.groups = set(self.pins)
        self.oracle_units = data.get('release_units')
        self.oracle_active = (self.groups - {g for unit in self.oracle_units for g in unit}
                              if self.oracle_units is not None else None)
        self.order = []
        self.queries, self.cores, self.tried, self.attempts, self.pending = [], [], [], [], []
        self.refuted = []
        self.prefix_view = self.full_view = self.full_builder = None
        self.selectors = {}
        self.solver_stats = {}
        self.measure_for_scope = {}
        self.physical_progress = 0.0
        self.query = None
        self.stage = 'prepare'
        self.search_cpu = 0.0
        self.native_calls = 0
        self.next_attempt = 0
        self.best = self.key = self.replay = self.proof = None
        self.deletion = None
        self._arena = self._prefix = self._full = None

    def __getstate__(self):
        return {name: value for name, value in vars(self).items() if not name.startswith('_')}

    def attach(self, arena, pointers=(0, 0), store=None):
        self._arena = arena
        self._store = store
        self._prefix, self._full = [KeptSolver(arena, address) if address else None
                                    for address in pointers]
        if self.full_builder is not None:
            self.full_builder.formula.solver = self._full
        if self._prefix is not None and 'prefix' in self.solver_stats:
            assert self._prefix.accum_stats() == self.solver_stats['prefix'], 'Prefix counters changed on restore'
        if self.query is not None and self.query['scope'] != 'prefix':
            scope = self.query['scope']
            if scope in self.solver_stats:
                assert self._full.accum_stats() == self.solver_stats[scope], 'Full counters changed on restore'

    def remember(self, candidate, label):
        by_glyph, by_position = reset_groups(self.supplied, self.sample, candidate['sites'], candidate['T'])
        errors = conflicts(by_glyph) + conflicts(by_position)
        if self.best is None or errors < self.best['contradictions']:
            self.best = dict(key=candidate, origin=label, contradictions=errors)
        return {i: next(iter(glyphs)) for i, glyphs in by_position.items()}, errors

    def prepare(self):
        if proof := reset_contradiction(self.supplied):
            self.finish_keyless(proof)
            return
        self.order = rank_units(short_scores(
            self.supplied, self.proposal, self.pins, self.rule['max_equal_moves']))
        solver = self._prefix = KeptSolver(self._arena)
        formula = MeteredFormula(solver)
        paths = CardPaths(formula, self.packet, self.menus)
        paths.seed(self.supplied, self.sample, self.rule['max_equal_moves'])
        connect_returns(paths, self.supplied, self.sample)
        pool = paths.pool
        for group in sorted(self.groups):
            kind, letter, value = self.pins[group]
            terms = pool.row_pins(letter, value) if kind == 'move' else [pool.sites[letter][value]]
            selector = self.selectors[group] = formula.fresh()
            for term in terms:
                formula.add(-selector, term)
        set_phases(solver, pool, self.proposal)
        self.prefix_view = projection(pool)
        self.prefix_formula = formula.counts()
        self.begin_measure('prefix', solver, pool)
        self.remember(self.proposal, 'proposal')
        self.stage = 'select'

    def begin_measure(self, scope, solver, pool):
        domains = physical_domains(pool)
        baseline = root_exclusions(solver, domains)
        self.measure_for_scope[scope] = dict(domains=domains, initial=list(map(len, baseline)),
                                             seen=list(map(set, baseline)))

    def measure(self, scope, solver):
        row = self.measure_for_scope[scope]
        for seen, excluded in zip(row['seen'], root_exclusions(solver, row['domains']), strict=True):
            seen.update(excluded)
        progress = exclusion_fraction(row['initial'], row['seen'], list(map(len, row['domains'])))
        self.physical_progress = max(self.physical_progress, progress)
        row['progress'] = progress

    def new_attempt(self, clock):
        if self.next_attempt >= self.rule['max_candidates']:
            units = None
        elif self.oracle_units is not None:
            units = self.oracle_units if self.next_attempt == 0 else None
            if units is not None:
                assert all(tuple(unit) in self.order for unit in units)
        else:
            units = select_release(self.cores, self.tried, self.order, self.rule['max_changes'])
        if units is None:
            if self.pending:
                index = self.pending[0]
                attempt = self.attempts[index]
                # Retain the first capped full solver in the single-scope
                # oracle. General release search must keep earlier capped
                # states separately while other candidate scopes are tried.
                assert attempt.get('full_checkpoint'), 'parked full solver is missing'
                self.current = index
                self.stage = 'continue'
            else:
                self.stage = 'CANDIDATES_EXHAUSTED'
            return
        released = sorted({group for unit in units for group in unit})
        active = sorted(self.groups - set(released))
        self.current = len(self.attempts)
        self.next_attempt += 1
        self.attempts.append(dict(released=released, active=active, units=units, hint=self.proposal,
                                  reset=None, prefix_status=None, full_status=None))
        self.queue('hitting-set', 'prefix', active, clock, self.rule['candidate_prefix_cpu_seconds'])

    def queue(self, phase, scope, active, clock, budget):
        self.query = dict(phase=phase, scope=scope, active=sorted(active), started=clock,
                          stop=clock + budget if budget is not None else None, slices=0)
        self.stage = 'solve'

    def start_delete(self, core, clock):
        self.deletion = dict(core=core, initial=core, remaining=list(reversed(core)), nonrefuted={})
        self.next_delete(clock)

    def next_delete(self, clock):
        deletion = self.deletion
        while deletion['remaining']:
            group = deletion['remaining'].pop(0)
            if group in deletion['core']:
                deletion['group'] = group
                self.queue('deletion', 'prefix', set(deletion['core']) - {group}, clock,
                           self.rule['delete_cpu_seconds'])
                return
        self.cores.append(deletion['core'])
        self.deletion = None
        self.stage = 'select'

    def finish_keyless(self, proof):
        self.stage, self.proof = 'PROVED_KEYLESS', proof

    def finish(self, key):
        assert all(site in row for site, row in zip(key['sites'], self.menus, strict=True))
        self.replay = certify(self.packet, key)
        self.stage, self.key = 'LEGAL_KEY', key

    def start_full(self, kind, clock):
        attempt = self.attempts[self.current]
        hint, reset = attempt['hint'], attempt['reset']
        packet, menus = self.packet, self.menus.copy()
        if kind == 'fixed-prefix':
            letters = {x for body in self.supplied['crib'] for x in body[:-1]}
            moves = dict(packet['moves']) | {x: hint['T'][x] for x in letters}
            names = dict(packet['names']) | reset
            packet = packet | {'moves': sorted(moves.items()), 'names': sorted(names.items())}
            menus = [[site] if self.counts[x] else menus[x] for x, site in enumerate(hint['sites'])]
        moves = dict(packet['moves'])
        for group in set(attempt['active']):
            pin, x, value = self.pins[group]
            if pin == 'move':
                moves[x] = value
            else:
                menus[x] = [value]
        packet = packet | {'moves': sorted(moves.items())}
        self._full = KeptSolver(self._arena)
        pool = self.full_builder = SiteReader(MeteredFormula(self._full), packet, menus)
        set_phases(self._full, pool, hint, reset)
        self.full_started = clock
        self.full_kind = kind
        self.stage = 'extend'

    def extend(self, clock):
        pool = self.full_builder
        limits = list(map(len, pool.paths))
        for m, body in enumerate(pool.packet['crib']):
            if limits[m] != len(body):
                limits[m] = min(limits[m] + 16, len(body))
                pool.extend(limits)
                return
        kind = self.full_kind
        self.full_view = projection(pool, full=True)
        self.full_formula = pool.formula.counts()
        scope = f'{self.current}/{kind}'
        self.begin_measure(scope, self._full, pool)
        self.full_builder = None
        budget = (self.rule['fixed_prefix_cpu_seconds'] if kind == 'fixed-prefix'
                  else self.rule['candidate_full_cpu_seconds'])
        start = (self.full_started if kind == 'fixed-prefix'
                 else self.attempts[self.current]['attempted'])
        self.queue(kind, scope, [], start, budget)

    def close_query(self, verdict, clock):
        query, self.query = self.query, None
        phase = query['phase']
        solver = self._prefix if query['scope'] == 'prefix' else self._full
        core = None
        if verdict is False and query['scope'] == 'prefix':
            inverse = {lit: group for group, lit in self.selectors.items()}
            core = sorted(inverse[lit] for lit in (solver.get_core() or []))
            self.refuted.append(core)
            if not core:
                self.finish_keyless('Exact supplied-prefix contradiction with every guessed pin open')
        self.queries.append(query | dict(verdict=verdict, core=core, cpu_seconds=clock-query['started']))
        if self.stage == 'PROVED_KEYLESS':
            return
        attempt = self.attempts[self.current]
        if phase == 'hitting-set':
            attempt['prefix_status'] = verdict
            if verdict is False:
                self.start_delete(core, clock)
                return
            if verdict is True:
                hint = selected_key(self.prefix_view, solver.get_model())
                reset, error = self.remember(hint, 'exact-prefix')
                assert error == 0, 'Exact prefix model disagrees with physical card replay'
                if key := read_key(self.packet, hint, reset):
                    self.finish(key)
                    return
                attempt.update(hint=hint, reset=reset)
            self.stage = 'attempt-full'
        elif phase == 'deletion':
            if verdict is False:
                self.deletion['core'] = core
            else:
                self.deletion['nonrefuted'][self.deletion['group']] = verdict
            self.next_delete(clock)
        elif verdict is True:
            self.finish(SiteReader.model_key(self.full_view, solver.get_model(), full=True))
        elif phase == 'fixed-prefix':
            attempt['fixed_prefix_status'] = verdict
            self.drop_full()
            self.stage = 'full'
        else:
            if verdict is False:
                self.refuted.append(attempt['active'])
                if not attempt['active']:
                    self.finish_keyless('Exact full reader with every guessed pin open')
                    return
            attempt['full_status'] = verdict
            if phase == 'full':
                self.tried.append(attempt['released'])
            if verdict is None:
                self.pending.append(self.current)
                self.stage = 'park'
            else:
                self.drop_full()
                self.stage = 'select'

    def drop_full(self):
        self._full.delete()
        self._full = self.full_view = None

    def park(self):
        # The frozen policy only returns to the first capped full attempt.
        # Later caps keep their scope records and have no future native calls.
        attempt = self.attempts[self.current]
        if self.current == self.pending[0]:
            free_disk()
            self._store.mkdir(parents=True, exist_ok=True)
            parked = self._store / f'parked-{self.current}.bin'
            self._arena.save(parked, self._prefix, self._full)
            attempt['full_checkpoint'] = pin(parked)
            attempt['full_view'] = self.full_view
        self.drop_full()
        self.stage = 'select'

    def continue_parked(self, clock):
        attempt = self.attempts[self.current]
        spec = attempt['full_checkpoint']
        self._prefix.delete()
        self._prefix = None
        self._arena.clear()
        (_, full), _ = self._arena.load(ROOT / verify(spec)['path'])
        # Release selection is final. Only the parked full solver can be called.
        self._full = KeptSolver(self._arena, full)
        self.full_view = attempt.pop('full_view')
        scope = f'{self.current}/full'
        assert self._full.accum_stats() == self.solver_stats[scope]
        self.queue('continuation', scope, [], clock, None)

    def solve_step(self, clock, quantum, end, bridge, deterministic=False):
        query = self.query
        solver = self._prefix if query['scope'] == 'prefix' else self._full
        now = clock()
        if query['stop'] is not None and now >= query['stop']:
            self.close_query(None, now)
            return
        remaining = quantum - now
        if query['stop'] is not None:
            remaining = min(remaining, query['stop'] - now)
        assumptions = [self.selectors[g] for g in query['active']]
        with timed_solver(solver, bridge) as (timer, _):
            if deterministic:
                # Keep the same deterministic safe points in both repair arms.
                # The outer CPU ceilings still decide when to leave each phase.
                solver.conf_budget(512)
            timer(min(end, awake() + (12 if deterministic else min(12, max(0.01, remaining)))))
            verdict = solver.solve_limited(assumptions=assumptions)
        query['slices'] += 1
        self.native_calls += 1
        stats = solver.accum_stats()
        old = self.solver_stats.get(query['scope'])
        if old is not None:
            assert all(stats[x] >= old[x] for x in old), 'Native search counters regressed'
        self.solver_stats[query['scope']] = stats
        if verdict is not False:
            self.measure(query['scope'], solver)
        if verdict is not None:
            self.close_query(verdict, clock())

    def run(self, cpu, end, bridge, deterministic=False):
        started = process_time()
        previous = self.search_cpu
        clock = lambda: previous + process_time() - started
        quantum = previous + cpu
        while self.stage not in {'LEGAL_KEY', 'PROVED_KEYLESS', 'CANDIDATES_EXHAUSTED'}:
            if clock() >= quantum or awake() >= end:
                break
            stage = self.stage
            if stage == 'prepare':
                self.prepare()
            elif stage == 'select':
                self.new_attempt(clock())
            elif stage == 'attempt-full':
                self.attempts[self.current]['attempted'] = clock()
                if self.attempts[self.current]['prefix_status'] is True:
                    self.start_full('fixed-prefix', clock())
                else:
                    self.stage = 'full'
            elif stage == 'full':
                self.start_full('full', clock())
            elif stage == 'extend':
                self.extend(clock())
            elif stage == 'solve':
                self.solve_step(clock, quantum, end, bridge, deterministic)
            elif stage == 'park':
                if self.oracle_units is not None:
                    scope = f'{self.current}/full'
                    self.queue('continuation', scope, [], clock(), None)
                else:
                    self.park()
            elif stage == 'continue':
                self.continue_parked(clock())
            else:
                raise ValueError(stage)
        self.search_cpu = clock()

    def progress(self):
        status = (self.stage if self.stage in {'LEGAL_KEY', 'PROVED_KEYLESS', 'CANDIDATES_EXHAUSTED'}
                  else 'CHECKPOINTED')
        mass = (1.0 if status == 'PROVED_KEYLESS'
                else closed_mass(self.refuted, self.groups, self.oracle_active))
        return dict(status=status, phase=self.stage, native_calls=self.native_calls,
                    search_cpu_seconds=self.search_cpu, scope_mass_closed=mass,
                    root_choice_log_volume_closed=self.physical_progress,
                    cpu_finish_scope=self.search_cpu / mass if mass else None,
                    cpu_finish_projection=self.search_cpu / self.physical_progress if self.physical_progress else None,
                    queries=self.queries, active_query=self.query, refutation_count=len(self.refuted),
                    stage_scopes=[dict(released=row['released'], prefix=row['prefix_status'],
                                       full=row['full_status']) for row in self.attempts],
                    native_stats=self.solver_stats, key=self.key, replay=self.replay, proof=self.proof)
