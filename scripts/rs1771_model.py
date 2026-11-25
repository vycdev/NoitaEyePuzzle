"""Minimum missed rotation sightings for an unordered reader bank."""

from collections import Counter
from itertools import combinations, permutations
from math import ceil
from random import Random
from time import perf_counter

from ortools.sat.python import cp_model

N = 83
READERS = 27
FLOOR = tuple(range(0, 79, 3))


def sightings(cipher, depth):
    """Keep each distinct prefix once, including distinct branches at one clock."""
    prefixes = {tuple(body[:t + 1]) for body in cipher for t in range(depth)}
    return Counter((prefix[-1], len(prefix) - 1) for prefix in prefixes)


def canonical(bank, n):
    return min(tuple(sorted((site - first) % n for site in bank)) for first in bank)


def overlap(bank, wanted, n):
    return max(sum((site + shift) % n in wanted for site in bank) for shift in range(n))


class Problem:
    def __init__(self, n, count, hits):
        self.n = n
        self.count = count
        self.hits = hits
        self.glyphs = tuple(sorted({glyph for glyph, _ in hits}))
        self.total = sum(hits.values())
        assert len(self.glyphs) <= n
        assert 0 < count < n and all(weight > 0 for weight in hits.values())
        self.support_grid = None

    def value(self, bank, places):
        assert len(bank) == self.count and set(bank) <= set(range(self.n))
        assert set(places) == set(self.glyphs) and len(set(places.values())) == len(places)
        assert set(places.values()) <= set(range(self.n))
        return sum(weight for (g, t), weight in self.hits.items()
                   if (places[g] - t) % self.n not in bank)

    def fixed(self, bank):
        """A minimum-cost injective assignment for one bank, exact by Hungarian."""
        import numpy as np
        from scipy.optimize import linear_sum_assignment

        if self.support_grid is None:
            # Coefficients of each reader in the score for every glyph/site pair.
            self.support_grid = np.zeros((self.n, len(self.glyphs), self.n), dtype=np.int16)
            index = {g: i for i, g in enumerate(self.glyphs)}
            for (g, t), weight in self.hits.items():
                for s in range(self.n):
                    self.support_grid[(s - t) % self.n, index[g], s] += weight
        support = self.support_grid[sorted(bank)].sum(axis=0, dtype=np.int32)
        rows, sites = linear_sum_assignment(support, maximize=True)
        places = {self.glyphs[i]: int(site) for i, site in zip(rows, sites, strict=True)}
        value = self.total - int(support[rows, sites].sum())
        assert value == self.value(bank, places)
        return value, places

    def incumbent(self, floor, seconds):
        """Find a feasible hint by alternating exact bank and assignment choices."""
        n, count = self.n, self.count
        rng = Random(1771)
        best = None
        start = perf_counter()
        for restart in range(24):
            if restart and perf_counter() - start >= seconds:
                break
            if not restart:
                bank = set(floor)
            elif restart % 4 == 0:
                bank = set(rng.sample(range(n), count))
            else:
                bank = set(best[1])
                changes = min(1 + restart % 6, count, n - count)
                added = rng.sample(sorted(set(range(n)) - bank), changes)
                bank.difference_update(rng.sample(sorted(bank), changes))
                bank.update(added)
            for _ in range(14):
                value, places = self.fixed(bank)
                if best is None or value < best[0]:
                    best = value, tuple(sorted(bank)), places
                if value == 0 or perf_counter() - start >= seconds:
                    break
                votes = Counter()
                for (g, t), weight in self.hits.items():
                    votes[(places[g] - t) % n] += weight
                new_bank = set(sorted(range(n),
                                      key=lambda s: (-votes[s], s not in bank, s))[:count])
                if bank == new_bank:
                    break
                bank = new_bank
            if best[0] == 0:
                break
        value, bank, places = best
        shift = bank[0]
        return value, {s - shift for s in bank}, {g: (site - shift) % n for g, site in places.items()}

    def model(self, hint=None, target=None, forbidden=()):
        n = self.n
        model = cp_model.CpModel()
        reader = [model.new_bool_var(f'R{s}') for s in range(n)]
        model.add(sum(reader) == self.count)
        model.add(reader[0] == 1)

        # One-hot encoding of c_g. Distinct sites for all seen glyphs suffice:
        # any such injection extends to a full deck on the remaining sites.
        place = {g: [model.new_bool_var(f'c{g}_{s}') for s in range(n)] for g in self.glyphs}
        for row in place.values():
            model.add_exactly_one(row)
        for column in zip(*place.values()):
            model.add_at_most_one(column)
        missed = {}
        for g, t in sorted(self.hits):
            missed[g, t] = bad = model.new_bool_var(f'v{g}_{t}')
            for s, at in enumerate(place[g]):
                read = reader[(s - t) % n]
                model.add_bool_or([~at, read, bad])
                model.add_bool_or([~at, ~read, ~bad])
        cost = sum(self.hits[hit] * bad for hit, bad in missed.items())
        if target is None:
            model.minimize(cost)
        else:
            model.add(cost == target)
        for bank in forbidden:
            # Every orbit representative admitted by R[0]=1 must be blocked.
            for first in bank:
                model.add_bool_or([~reader[(s - first) % n] for s in bank])
        if hint:
            value, bank, places = hint
            assert 0 in bank and value == self.value(bank, places)
            for s, lit in enumerate(reader):
                model.add_hint(lit, int(s in bank))
            for g, row in place.items():
                for s, lit in enumerate(row):
                    model.add_hint(lit, int(places[g] == s))
            for (g, t), bad in missed.items():
                model.add_hint(bad, int((places[g] - t) % n not in bank))
        return model, reader, place

    def solve(self, seconds, hint_floor=None, planted_hint=None, target=None, forbidden=()):
        start = perf_counter()
        hint = planted_hint
        if hint_floor is not None:
            hint = self.incumbent(hint_floor, min(0.40, seconds / 10))
        if hint and hint[0] == 0 and target is None:
            return dict(status='TRIVIAL_OPTIMUM', lower=0, upper=0,
                        bank=canonical(hint[1], self.n), seconds=perf_counter() - start)
        model, reader, place = self.model(hint, target, forbidden)
        solver = cp_model.CpSolver()
        solver.parameters.num_workers = 1
        solver.parameters.random_seed = 1771
        solver.parameters.max_time_in_seconds = max(.001, seconds - (perf_counter() - start))
        status = solver.solve(model)
        if status == cp_model.MODEL_INVALID or (target is None and status == cp_model.INFEASIBLE):
            raise RuntimeError(solver.response_stats())
        lower = max(0, ceil(solver.best_objective_bound - 1e-7)) if target is None else None
        upper, bank = None, None
        if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            bank = {s for s, lit in enumerate(reader) if solver.value(lit)}
            places = {g: next(s for s, lit in enumerate(row) if solver.value(lit))
                      for g, row in place.items()}
            upper = self.value(bank, places)
            assert upper == (int(round(solver.objective_value)) if target is None else target)
        if hint and (upper is None or hint[0] < upper):
            upper, bank = hint[:2]
        assert upper is None or lower is None or lower <= upper
        return dict(status=solver.status_name(status), lower=lower, upper=upper,
                    bank=canonical(bank, self.n) if bank is not None else None,
                    seconds=perf_counter() - start, conflicts=solver.num_conflicts,
                    branches=solver.num_branches)


def exhaustive(problem):
    """Literal small-bank and injective-placement oracle without solver code."""
    n, count = problem.n, problem.count
    optimum = problem.total
    layouts = set()
    for rest in combinations(range(1, n), count - 1):
        bank = {0, *rest}
        base = canonical(bank, n)
        if tuple(sorted(bank)) != base:
            continue
        value = min(
            sum(weight for (g, t), weight in problem.hits.items()
                if (places[g] - t) % n not in bank)
            for sites in permutations(range(n), len(problem.glyphs))
            for places in [dict(zip(problem.glyphs, sites, strict=True))]
        )
        if value < optimum:
            optimum, layouts = value, set()
        if value == optimum:
            layouts.add(base)
    return optimum, layouts


def enumerate_layouts(problem, optimum, seconds, first):
    """Census optimal banks modulo rotation by one bank no-good per orbit."""
    start = perf_counter()
    layouts = {tuple(first)}
    last = None
    while perf_counter() - start < seconds:
        last = problem.solve(seconds - (perf_counter() - start), target=optimum,
                             forbidden=sorted(layouts))
        if last['bank'] is None:
            return layouts, last['status'] == 'INFEASIBLE'
        witness = tuple(last['bank'])
        assert witness not in layouts
        layouts.add(witness)
    return layouts, False
