"""Exact short card-path constraints for reopening reader sites."""
from functools import cache
from time import process_time

from cg1426_pool import MeteredFormula
from cw1656_worker import timed_solver
from fs1795_reader import SiteReader
from ft1578_runtime import awake, write
from sc1409_replay_sat import FALSE, TRUE
from sp1788_paths import pairs
from wt1694_solver import solver_for


def conjunction(formula, literals):
    unique = set(literals) - {TRUE}
    if not unique:
        return TRUE
    if FALSE in unique or any(-lit in unique for lit in unique):
        return FALSE
    if len(unique) == 1:
        return next(iter(unique))
    out = formula.fresh()
    for lit in sorted(unique):
        formula.add(-out, lit)
    formula.add(out, *(-lit for lit in sorted(unique)))
    return out


def bit_match(formula, left, right):
    if left == right or left == -right:
        return TRUE if left == right else FALSE
    if abs(left) == 1:
        return right if left == TRUE else -right
    if abs(right) == 1:
        return left if right == TRUE else -left
    flag = formula.fresh()
    formula.equality(flag, left, right)
    formula.equality(-flag, left, -right)
    return flag


class ShortPaths:
    """Conserve card identity along bounded signed paths through exact move rows."""

    def __init__(self, formula, packet, supplied, menus):
        self.formula = formula
        self.pool = SiteReader(formula, packet, menus)
        self.n = packet['n']
        self.width = self.pool.label_width

        @cache
        def site(letter, clock):
            return self.bits(self.pool.sites[letter], clock)

        @cache
        def endpoints(letter, clock):
            return [self.bits(endpoint.guards, clock) for endpoint in self.pool.rows[letter]]

        @cache
        def route(letter, clock, hops):
            if not hops:
                return site(letter, clock)
            previous = route(letter, clock, hops[:-1])
            row, at, direction = hops[-1]
            a, b, c, d = endpoints(row, at)
            if direction == 1:
                return self.swap(self.swap(previous, a, b), c, d)
            return self.swap(self.swap(previous, c, d), a, b)

        self.paths = 0
        for x, y, t, u, equal, _, hops in pairs(supplied):
            if len(hops) <= 1 or (equal and len(hops) <= 3):
                match = self.matches(route(x, t % self.n, hops), site(y, u % self.n))
                formula.add(match if equal else -match)
                self.paths += 1

    def bits(self, choices, clock):
        return self.formula.bits({(p + clock) % self.n: guard for p, guard in choices.items()},
                                 self.width)

    def matches(self, a, b):
        return conjunction(self.formula, [bit_match(self.formula, x, y) for x, y in zip(a, b, strict=True)])

    def swap(self, before, one, two):
        f = self.formula
        first, second = self.matches(before, one), self.matches(before, two)
        out = [f.fresh() for _ in before]
        for old, new, a, b in zip(before, out, one, two, strict=True):
            f.equality(first, new, b)
            f.equality(second, new, a)
            f.add(first, second, -old, new)
            f.add(first, second, old, -new)
        return out


def audit(data, output, end, budget, bridge):
    """A short-path contradiction excludes a key even with all other sites open."""
    started = process_time()
    packet, supplied = data['packet'], data['supplied']
    anchor = supplied['anchor']
    menus = [[0] if x == anchor else list(range(packet['n'])) for x in range(packet['a'])]
    with solver_for('stock') as solver, timed_solver(solver, bridge) as (timer, _):
        formula = MeteredFormula(solver)
        encoded = ShortPaths(formula, packet, supplied, menus)
        pins = {encoded.pool.sites[x][p]: x for x, p in data['settled'] if x != anchor}
        assumptions = list(pins)
        if witness := data.get('known_key'):
            assert witness['sites'][anchor] == 0
            assumptions.extend(encoded.pool.site_pins(witness['sites']))
            assumptions.extend(lit for x, row in enumerate(witness['T'])
                               for lit in encoded.pool.row_pins(x, row))
        answer = None
        while (left := started + budget - process_time()) > 0 and awake() < end:
            timer(min(end, awake() + min(20., left)))
            answer = solver.solve_limited(assumptions=assumptions)
            if answer is not None:
                break
        write(output, dict(status={False: 'PROVED_KEYLESS', True: 'RELAXATION_SAT',
                                  None: 'SEARCH_CAP'}[answer],
                           core=[pins[lit] for lit in (solver.get_core() or []) if lit in pins]
                           if answer is False else [],
                           formula=formula.counts(), paths=encoded.paths, stats=solver.accum_stats(),
                           cpu_seconds=process_time() - started))
