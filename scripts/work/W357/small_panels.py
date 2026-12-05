"""Localize the shared-source contradiction to a small panel subset."""

import argparse
from collections import Counter
from itertools import combinations
import json
from time import process_time

from run357 import CATALOGUE_CPU, RESULTS, save
from commute_linear import BudgetReached
from domains import complete_fixed
from intersection import CATALOGUES, alternate_words, datasets
from model import Model
from replay import rebuild, replay
from sensitivity import encode, union_words
from short_proof import check_small_proof, extract
from solve import search


REQUIRED = (1, 2, 4)


def models(sample, routes, alternate, kept):
    links = {pair for pair, sources in routes[0].items()
             if sources & routes[1].get(pair, set()) and all(p in kept for p, _ in pair)}
    csv_links = {pair for pair, sources in alternate[0].items()
                 if sources & alternate[1].get(pair, set()) and all(p in kept for p, _ in pair)}
    assert links == csv_links
    phase = tuple(tuple(row if i in kept else () for i, row in enumerate(rows)) for rows in sample)
    words, independent = union_words(phase[0], links), alternate_words(phase[1], csv_links)
    assert words == independent and phase[0] == phase[1]
    m = Model(words, phase[0], 83)
    other = rebuild(independent, phase[1], 83)
    assert m.steps == other.steps and m.clauses == other.clauses
    return m, other, links


def main():
    start = process_time()
    stages = ('', '_paths', '_short', '_sensitivity', '_integer', '_quadratic', '_torsion', '_minimum',
              '_domains', '_hybrid', '_panels', '_sparse_controls', '_side_reset')
    prior_shared = sum(json.loads((RESULTS / f'{stem}.json').read_text())['cpu_seconds']
                       for stem in ('intersection', 'intersection_torsion', 'intersection_audit'))
    budgets = []
    for name in CATALOGUES:
        used = sum(json.loads((RESULTS / f'{name}{suffix}.json').read_text())['cpu_seconds']
                   for suffix in stages if (RESULTS / f'{name}{suffix}.json').exists())
        budgets.append(CATALOGUE_CPU - used - prior_shared - 10)
    allowance = min(95, *budgets)
    assert allowance > 4
    sample, routes, csv = datasets()
    others = sorted(set(range(9)) - set(REQUIRED))
    masks, proofs, counts = [], [], Counter()
    for number in range(len(others) + 1):
        for extra in combinations(others, number):
            setup = process_time()
            if setup > start + allowance - 3:
                break
            kept = tuple(sorted((*extra, *REQUIRED)))
            m, independent, links = models(sample, routes, csv, kept)
            result = search(m, False, setup + 1.00)
            try:
                checked = replay(independent, result, False, setup + 1.39)
            except BudgetReached:
                result = {'status': 'UNKNOWN', 'stats': result['stats']}
                checked = None
            spent = process_time() - setup
            assert spent < 1.40
            result['replay'] = checked
            if result['status'] == 'UNSAT' and 'proof' in result:
                core = extract(m, result, links)
                verify = check_small_proof(independent, core, lambda a, b: csv[0][a, b] & csv[1][a, b])
                result.update(core=core, local_core_replay=verify)
            masks.append((kept, len(links), result['status']))
            proofs.append(result)
            counts[result['status']] += 1
            if result['status'] == 'UNSAT':
                break
        if counts['UNSAT']:
            break
    spent = process_time() - start
    assert spent < allowance
    save('intersection_panels', {'catalogues': CATALOGUES, 'required_panels': REQUIRED, 'declared_supersets': 64,
                                  'counts': counts, 'masks': masks, 'payload_codec': 'zlib+base85+JSON',
                                  'proof_entries': encode(proofs), 'cpu_seconds': spent})
    print(dict(counts), masks[-1] if masks else None, spent)


def lower():
    start = process_time()
    previous_shared = json.loads((RESULTS / 'intersection_panels.json').read_text())['cpu_seconds']
    old_audits = [json.loads((RESULTS / f'{name}_audit.json').read_text()) for name in CATALOGUES]
    allowance = min(105, *(CATALOGUE_CPU - audit['cumulative_cpu_seconds'] - previous_shared - 8
                           for audit in old_audits))
    assert allowance > 4
    sample, routes, alternate = datasets()
    records, payload, counts = [], [], Counter()
    for size in (1, 2):
        for selected in combinations(range(9), size):
            case = process_time()
            if case + 2.2 >= start + allowance:
                break
            m, independent, links = models(sample, routes, alternate, selected)
            result = search(m, False, case + 1.65)
            full = None
            try:
                result['replay'] = replay(independent, result, False, case + 2.10)
            except BudgetReached:
                result = {'status': 'UNKNOWN', 'stats': result['stats'], 'replay': None}
            if result['status'] == 'FEASIBLE':
                full = complete_fixed(m, result['witness'], independent)
            counts[f'{size}_{result["status"]}'] += 1
            if full is not None:
                counts[f'{size}_{full["status"]}'] += 1 if full['status'] != 'FEASIBLE' else 0
                if full['status'] == 'FEASIBLE':
                    counts[f'{size}_literal_deck'] += 1
            records.append([selected, len(links), result['status'], full['status'] if full else None])
            payload.append({'unsigned': result, 'full': full})
            assert process_time() - case < 2.15
    elapsed = process_time() - start
    assert elapsed < allowance
    save('intersection_smaller_panels', {'catalogues': CATALOGUES, 'declared_scopes': 45, 'counts': counts,
                                          'masks': records, 'payload_codec': 'zlib+base85+JSON',
                                          'proof_entries': encode(payload), 'cpu_seconds': elapsed})
    print(dict(counts), 'CPU seconds', elapsed)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('localize', 'lower'), nargs='?', default='localize')
    if parser.parse_args().stage == 'lower':
        lower()
    else:
        main()
