"""Exhaust one output transposition, keeping each legal normalized table."""

import argparse
from collections import Counter
import signal
from time import process_time

from protocol import BULK, CPU_CAP, DOSES, FIT, HELD, P, charts, positions, projections, read_json, relabel, write_json
from algebra import evaluate_table, latin_collisions, monomials
from family import family_of
from hyperbola import lagrange_replay, read_restriction


class CpuCap(Exception):
    pass


def hit_cap(_signum, _frame):
    raise CpuCap


def subtract_scaled(vector, factor, other, p):
    return [(value - factor * b) % p for value, b in zip(vector, other)]


def linear_form(weights, values, p):
    return sum(factor * values[i] for i, factor in weights) % p


def sparse(weights):
    return tuple((i, value) for i, value in enumerate(weights) if value)


class Stencil:
    """Precompute which observations determine other observations and coefficients."""

    def __init__(self, cells, p):
        self.cells = tuple(cells)
        self.p = p
        self.basis = {}
        self.checks = []
        width = len(cells)
        for i, cell in enumerate(cells):
            row = list(monomials(*cell, p))
            weights = [0] * width
            weights[i] = 1
            for leading, (pivot, combination) in sorted(self.basis.items()):
                if row[leading]:
                    factor = row[leading]
                    row = subtract_scaled(row, factor, pivot, p)
                    weights = subtract_scaled(weights, factor, combination, p)
            leading = next((j for j, value in enumerate(row) if value), None)
            if leading is None:
                assert weights[i] == 1
                self.checks.append((i, sparse([(-a) % p for a in weights[:i]])))
            else:
                inverse = pow(row[leading], -1, p)
                self.basis[leading] = ([inverse * a % p for a in row],
                                       [inverse * a % p for a in weights])
        self.rank = len(self.basis)
        self.builders = [(j, sparse(weights), sparse(row[j + 1:]))
                         for j, (row, weights) in sorted(self.basis.items(), reverse=True)]

    def first_contradiction(self, word):
        for i, weights in self.checks:
            expected = linear_form(weights, word, self.p)
            if word[i] != expected:
                return i, expected, word[i]
        return None

    def coefficient_solution(self, word):
        assert self.rank == 16
        coefficients = [0] * 16
        for j, weights, tail in self.builders:
            rhs = linear_form(weights, word, self.p)
            coefficients[j] = (rhs - sum(a * coefficients[j + 1 + k] for k, a in tail)) % self.p
        return tuple(coefficients)


def solve_word(stencil, word, full_tables):
    p = stencil.p
    failure = stencil.first_contradiction(word)
    if failure:
        return 'ambient_contradiction', failure
    if stencil.rank == 16:
        coefficients = stencil.coefficient_solution(word)
    else:
        assert p == P and stencil.cells[:9] == FIT[:9]
        values = lagrange_replay([(x, z) for (x, _), z in zip(stencil.cells[:7], word[:7])])
        coefficients = read_restriction(values)
        if coefficients is None:
            return 'no_extension', values
    for i, ((x, y), z) in enumerate(zip(stencil.cells, word)):
        fit = evaluate_table(coefficients, x, y, p)
        if fit != z:
            assert stencil.rank < 16
            return 'fitted_contradiction', (coefficients, i, fit, z)
    if coefficients not in full_tables:
        table = tuple(tuple(evaluate_table(coefficients, x, y, p) for y in range(p))
                      for x in range(p))
        collision = next(latin_collisions(table), None)
        assert (collision is None) == (family_of(coefficients, p) is not None)
        full_tables[coefficients] = table, collision
    _, collision = full_tables[coefficients]
    if collision:
        return 'illegal_table', (coefficients, collision)
    return 'accepted', coefficients


def solve_dose(stencil, word, held):
    full_tables = {}
    survivors = {}
    certificates = []
    outcome_counts = Counter()
    menu = charts(stencil.p)
    for decoded, indices in projections(word, stencil.p).items():
        outcome, data = solve_word(stencil, decoded, full_tables)
        certificates.append((indices[0], outcome, data))
        outcome_counts[outcome] += len(indices)
        if outcome != 'accepted':
            continue
        table = full_tables[data][0]
        record = survivors.setdefault(table, {'coefficients': data, 'table': table,
                                              'normalized_forecast': positions(table, held),
                                              'chart_forecasts': []})
        assert record['coefficients'] == data
        for i in indices:
            record['chart_forecasts'].append((i, relabel(record['normalized_forecast'], menu[i])))
    assert sum(outcome_counts.values()) == len(menu)
    return {'rank': stencil.rank, 'outcomes': outcome_counts, 'certificates': certificates,
            'survivors': list(survivors.values())}


def run(public):
    assert public['field'] == P and [tuple(cell) for cell in public['fit']] == list(FIT)
    assert [tuple(cell) for cell in public['held']] == list(HELD)
    stencils = {dose: Stencil(FIT[:9 * dose], P) for dose in DOSES}
    tickets = []
    original = signal.signal(signal.SIGPROF, hit_cap)
    try:
        for ticket in public['tickets']:
            start = process_time()
            cases = {}
            capped = False
            signal.setitimer(signal.ITIMER_PROF, CPU_CAP)
            try:
                for case in ticket:
                    cases[case['id']] = {}
                    for dose in DOSES:
                        cases[case['id']][str(dose)] = solve_dose(stencils[dose], case['labels'][:9 * dose], HELD)
            except CpuCap:
                capped = True
            finally:
                signal.setitimer(signal.ITIMER_PROF, 0)
            tickets.append({'cpu_seconds': round(process_time() - start, 6), 'capped': capped, 'cases': cases})
    finally:
        signal.signal(signal.SIGPROF, original)
    return tickets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('fitted_hash')
    args = parser.parse_args()
    public = read_json(BULK / 'fitted.json', args.fitted_hash)
    tickets = run(public)
    sealed = {'fitted_hash': args.fitted_hash, 'answer_hash': public['answer_hash'], 'tickets': tickets}
    digest = write_json(BULK / 'sealed.json', sealed)
    print(f'sealed {digest}  {len(tickets)} tickets  {sum(t["capped"] for t in tickets)} capped')


if __name__ == '__main__':
    main()
