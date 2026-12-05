"""Project unsigned constraints before completing harmless unused glyph sites."""

import argparse
from collections import Counter
import json
from time import process_time

from run357 import CATALOGUE_CPU, RESULTS, save
from commute_linear import BudgetReached
from domains import complete_fixed, solve_domains, verify_domains
from intersection import CATALOGUES, datasets
from model import Model, check_witness
from replay import rebuild, replay
from sensitivity import encode
from small_panels import models
from solve import search
from w357_controls import chart_oracle, literal_oracle


class Projection:
    def __init__(self, base, independent=False, full=False):
        self.base = base
        self.full = full
        self.words, self.rows = base.words, base.rows
        self.steps, self.prime, self.start = base.steps, base.prime, base.start
        self.indices = []
        active = set()
        for i, (a, b) in enumerate(base.clauses):
            left, right = self.steps[a], self.steps[b]
            if independent:
                endpoints_left = {left.previous, left.current}
                endpoints_right = {right.previous, right.current}
                if not full and endpoints_left == endpoints_right:
                    continue
                active.update(endpoints_left | endpoints_right)
            else:
                if not full and left.edge == right.edge:
                    continue
                active.update((*left.edge, *right.edge))
            self.indices.append(i)
        self.cards = tuple(sorted(active - {self.start}))
        self.clauses = [base.clauses[i] for i in self.indices]
        if len(self.cards) < 2:
            # Keep two names for the coordinate gauge. They add no constraints.
            self.cards = tuple(sorted(set(self.cards) | set(base.cards[:2])))

    def branch(self, index, bit):
        return self.base.branch(self.indices[index], bit)

    def witness(self, chart, negative_actions=None):
        projected = {'coordinates': {card: chart[card] for card in self.cards}, 'start': chart[self.start]}
        if self.full:
            assert negative_actions is not None
            finished = extension(self.base, projected)
            full = {**finished['coordinates'], self.start: finished['start']}
            return self.base.witness(full, negative_actions)
        assert negative_actions is None
        return projected


def extension(model, witness):
    p = model.prime
    chart = witness['coordinates'].copy()
    spare = iter(sorted(set(range(p)) - set(chart.values())))
    for c in model.cards:
        if c not in chart:
            chart[c] = next(spare)
    at, second = (chart[c] for c in model.cards[:2])
    scale = pow((second - at) % p, -1, p)
    return {'coordinates': {c: (x - at) * scale % p for c, x in chart.items()},
            'start': (witness['start'] - at) * scale % p}


def verifiable(independent, result, engine, deadline=float('inf')):
    if result['status'] == 'FEASIBLE':
        complete = extension(independent.base, result['witness'])
        checked = check_witness(independent.base.words, independent.base.rows, independent.prime, complete, False)
        return checked, complete
    if engine == 'sign':
        return replay(independent, result, False, deadline), None
    return verify_domains(independent, result, deadline), None


def controls():
    start = process_time()
    words, possible, _ = literal_oracle(5)
    counts = Counter()
    for i, j in sorted(possible)[::7]:
        menu = (words[i], words[j])
        for rows in sorted(possible[i, j])[::3]:
            solver = Projection(Model(menu, rows, 5))
            verifier = Projection(rebuild(menu, rows, 5), True)
            assert solver.cards == verifier.cards and solver.clauses == verifier.clauses
            result = search(solver, False)
            checked, _ = verifiable(verifier, result, 'sign')
            assert checked is not None
            assert (result['status'] == 'FEASIBLE') == chart_oracle(menu, rows, 5)
            counts[result['status']] += 1
    return {'tiny': counts, 'cpu_seconds': process_time() - start}


def run():
    start = process_time()
    previous = json.loads((RESULTS / 'intersection_smaller_panels.json').read_text())
    current_global = previous['cpu_seconds']
    available = [CATALOGUE_CPU - json.loads((RESULTS / f'{name}_audit.json').read_text())['cumulative_cpu_seconds']
                 - current_global - 12 for name in CATALOGUES]
    budget = min(86, *available)
    assert budget > 8
    sample, routes, alternate = datasets()
    resume = [scope for scope, _, status, _ in previous['masks'] if status == 'UNKNOWN' and len(scope) == 2]
    assert len(resume) == 16
    details, counts = [], Counter()
    for scope in resume:
        case = process_time()
        if case + 5.2 >= start + budget:
            break
        primary, independent, links = models(sample, routes, alternate, scope)
        projected = Projection(primary)
        other = Projection(independent, True)
        assert projected.cards == other.cards and projected.clauses == other.clauses
        result = search(projected, False, case + 2.45)
        engine = 'sign'
        if result['status'] == 'UNKNOWN':
            result = solve_domains(projected, case + 4.85)
            engine = 'domain'
        try:
            checked, complete = verifiable(other, result, engine, case + 5.12)
        except BudgetReached:
            result = {'status': 'UNKNOWN', 'stats': result['stats']}
            checked, complete = None, None
        elapsed = process_time() - case
        assert elapsed < 5.2
        full = complete_fixed(primary, complete, independent) if complete else None
        counts[result['status']] += 1
        if full and full['status'] == 'FEASIBLE':
            counts['physical_deck'] += 1
        details.append({'scope': scope, 'links': len(links), 'active_names': len(projected.cards),
                        'observed_names': len(primary.cards), 'engine': engine, 'result': result,
                        'completed_chart': complete, 'full': full, 'replay': checked})
    elapsed = process_time() - start
    assert elapsed < budget
    save('intersection_active', {'scopes': len(resume), 'counts': counts, 'results': encode(details),
                                 'payload_codec': 'zlib+base85+JSON', 'cpu_seconds': elapsed})
    print(dict(counts), elapsed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('controls', 'open-pairs'))
    if parser.parse_args().stage == 'controls':
        save('active_controls', controls())
    else:
        run()


if __name__ == '__main__':
    main()
