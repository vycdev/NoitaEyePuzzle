"""Replay the shared anchor proof while resolving its nonunit integer leaves."""

import json
from time import process_time

from intersection import CATALOGUES, alternate_words, datasets
from model import Model
from replay import rebuild, replay
from run357 import CATALOGUE_CPU, RESULTS, save
from sensitivity import union_words
from torsion import solve_torsion, verify


def main():
    start = process_time()
    stages = ('', '_paths', '_short', '_sensitivity', '_integer', '_quadratic', '_torsion', '_minimum', '_domains')
    previous = json.loads((RESULTS / 'intersection.json').read_text())
    remaining = []
    for name in CATALOGUES:
        used = sum(json.loads((RESULTS / f'{name}{suffix}.json').read_text())['cpu_seconds']
                   for suffix in stages if (RESULTS / f'{name}{suffix}.json').exists())
        remaining.append(CATALOGUE_CPU - used - previous['cpu_seconds'] - 8)
    budget = min(80, *remaining)
    assert budget > 8
    sample, routes, backups = datasets()
    primary_links = {pair for pair in set(routes[0]) & set(routes[1]) if routes[0][pair] & routes[1][pair]}
    csv_links = {pair for pair, sources in backups[0].items() if sources & backups[1].get(pair, set())}
    words, other_words = union_words(sample[0], primary_links), alternate_words(sample[1], csv_links)
    assert primary_links == csv_links and other_words == words
    primary, independent = Model(words, sample[0], 83), rebuild(other_words, sample[1], 83)
    fixed = previous['scopes'][1]['unsigned']
    assert len(primary_links) == previous['scopes'][1]['original_links']
    replay(independent, fixed, False, start + budget - 6)
    found = solve_torsion(primary, start + budget - 4, guide=fixed['proof'], extra_depth=2)
    verification = verify(independent, found)
    elapsed = process_time() - start
    assert elapsed < budget
    save('intersection_torsion', {'catalogues': CATALOGUES, 'strict_shared_links': len(primary_links),
                                  'integer': found, 'replay': verification, 'cpu_seconds': elapsed})
    print(found['status'], verification, found.get('open_guided_leaves'), elapsed)


if __name__ == '__main__':
    main()
