"""Decide the one smaller scope missing a full physical completion."""

import argparse
from collections import Counter
import json
from time import process_time

from active import Projection
from commute_linear import BudgetReached
from intersection import CATALOGUES, datasets
from model import Model
from replay import rebuild, replay
from run357 import CATALOGUE_CPU, RESULTS, save
from small_panels import models
from solve import search
from w357_controls import literal_oracle


def verify(other, result, deadline=float('inf')):
    return replay(other.base if result['status'] == 'FEASIBLE' else other, result, True, deadline)


def controls():
    start = process_time()
    count = Counter()
    words, possible, dihedral = literal_oracle(5)
    for i, j in sorted(possible)[::11]:
        menu = (words[i], words[j])
        for rows in sorted(possible[i, j])[::4]:
            primary = Projection(Model(menu, rows, 5), full=True)
            other = Projection(rebuild(menu, rows, 5), independent=True, full=True)
            assert primary.clauses == other.clauses and primary.cards == other.cards
            result = search(primary, True)
            assert (result['status'] == 'FEASIBLE') == (rows in dihedral[i, j])
            assert verify(other, result) is not None
            count[result['status']] += 1
    return {'tiny': count, 'cpu_seconds': process_time() - start}


def run():
    start = process_time()
    prior = sum(json.loads((RESULTS / f'{stem}.json').read_text())['cpu_seconds'] for stem in
                ('intersection_smaller_panels', 'intersection_smaller_panels_audit', 'intersection_active'))
    old = max(json.loads((RESULTS / f'{name}_audit.json').read_text())['cumulative_cpu_seconds'] for name in CATALOGUES)
    budget = min(55, CATALOGUE_CPU - old - prior - 8)
    assert budget > 7
    previous = json.loads((RESULTS / 'intersection_smaller_panels.json').read_text())
    outstanding, = [(panels, count) for panels, count, status, full in previous['masks']
                    if status == 'FEASIBLE' and full == 'incompatible_fixed_chart']
    scope, old_links = outstanding
    assert scope == [1, 2]
    sample, routes, alternate = datasets()
    m, other, links = models(sample, routes, alternate, scope)
    assert previous['counts']['1_literal_deck'] == 9 and old_links == len(links)
    projected = Projection(m, full=True)
    independent = Projection(other, independent=True, full=True)
    assert projected.cards == independent.cards and projected.clauses == independent.clauses
    result = search(projected, True, start + budget - 6)
    try:
        verification = verify(independent, result, start + budget - 1)
    except BudgetReached:
        result['unreplayed_status'] = result['status']
        result['status'] = 'UNKNOWN'
        verification = None
    spent = process_time() - start
    assert spent < budget
    save('intersection_final_pair', {'panels': scope, 'links': old_links, 'observed_names': len(m.cards),
                                     'active_names': len(projected.cards), 'result': result,
                                     'replay': verification, 'cpu_seconds': spent})
    print(scope, result['status'], verification, spent)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('controls', 'W1-E2'))
    if parser.parse_args().stage == 'controls':
        save('final_pair_controls', controls())
    else:
        run()


if __name__ == '__main__':
    main()
