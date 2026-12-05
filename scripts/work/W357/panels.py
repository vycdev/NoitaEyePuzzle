"""Unsigned sensitivity to removing complete panels from fixed catalogues."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from time import process_time

from run357 import CATALOGUE_CPU, RESULTS, TARGET, eye_models, save
from commute_linear import BudgetReached
from intersection import CATALOGUES, alternate_words
from model import Model
from replay import rebuild, replay
from reset_graph import eye_inputs, replay_incidence
from sensitivity import encode, union_words
from solve import search


def filtered(model, independent, origins, columns, removed):
    body = tuple(row if i not in removed else () for i, row in enumerate(model.rows))
    checked_body = tuple(row if i not in removed else () for i, row in enumerate(independent.rows))
    kept = {pair for pair in origins if all(p not in removed for p, _ in pair)}
    certified = defaultdict(set)
    for key, column in columns.columns.items():
        retained = sorted(cell for cell in column if cell[0] not in removed)
        for pair in combinations(retained, 2):
            certified[pair].add(key)
    assert certified.keys() == kept and all(origins[pair] == sources for pair, sources in certified.items())
    direct = union_words(body, kept)
    alternative = alternate_words(checked_body, certified)
    assert direct == alternative and body == checked_body
    primary = Model(direct, body, model.prime)
    other = rebuild(alternative, checked_body, independent.prime)
    assert primary.steps == other.steps and primary.clauses == other.clauses
    return primary, other, len(kept)


def run(catalogue):
    start = process_time()
    stages = ('', '_paths', '_short', '_sensitivity', '_integer', '_quadratic', '_torsion', '_minimum',
              '_domains', '_hybrid', '_sparse_controls')
    prior = sum(json.loads((RESULTS / f'{catalogue}{suffix}.json').read_text())['cpu_seconds']
                for suffix in stages if (RESULTS / f'{catalogue}{suffix}.json').exists())
    prior += sum(json.loads((RESULTS / f'{shared}.json').read_text())['cpu_seconds']
                 for shared in ('intersection', 'intersection_torsion'))
    allowance = min(115, CATALOGUE_CPU - prior - 12)
    assert allowance > 4
    model, alternative, graph, patterns, _ = eye_models(catalogue)
    _, csv = eye_inputs()
    columns = replay_incidence(csv, patterns, 'all', TARGET, False)
    results, details, counts = [], [], Counter()
    for size in (1, 2):
        for mask in combinations(range(len(model.rows)), size):
            case = process_time()
            if case + 2.5 >= start + allowance:
                break
            m, other, links = filtered(model, alternative, graph.edges, columns, mask)
            result = search(m, False, case + 1.65)
            try:
                result['replay'] = replay(other, result, False, case + 2.23)
            except BudgetReached:
                result = {'status': 'UNKNOWN', 'unreplayed_status': result['status'], 'stats': result['stats']}
            elapsed = process_time() - case
            assert elapsed < 2.25
            counts[f'{size}_{result["status"]}'] += 1
            results.append([mask, result['status'], links, len(m.cards), round(elapsed, 6)])
            details.append(result)
    spent = process_time() - start
    assert spent < allowance
    save(f'{catalogue}_panels', {'catalogue': catalogue, 'declared_masks': 45, 'counts': counts,
                                 'masks': results, 'payload_codec': 'zlib+base85+JSON',
                                 'proof_entries': encode(details), 'cpu_seconds': spent})
    print(catalogue, dict(counts), spent)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=CATALOGUES)
    run(parser.parse_args().stage)


if __name__ == '__main__':
    main()
