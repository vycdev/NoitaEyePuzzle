"""Rebuild each short algebraic proof against published catalogue columns."""

import argparse
import json
from time import process_time

from run357 import CATALOGUE_CPU, RECIPES, RESULTS, TARGET, eye_models, save
from reset_graph import eye_inputs, replay_incidence
from short_proof import check_small_proof, controls, extract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('controls', *RECIPES))
    name = parser.parse_args().stage
    start = process_time()
    if name == 'controls':
        save('short_controls', controls())
        return
    baseline = json.loads((RESULTS / f'{name}.json').read_text())
    path_receipt = json.loads((RESULTS / f'{name}_paths.json').read_text())
    prior = baseline['cpu_seconds'] + path_receipt['cpu_seconds']
    allowance = min(18, CATALOGUE_CPU - prior - 8)
    assert allowance > 0
    primary_result = baseline['relaxation']
    assert primary_result['status'] == 'UNSAT' and 'proof' in primary_result
    primary, independent, graph, catalogue, _ = eye_models(name)
    _, csv = eye_inputs()
    incidence = replay_incidence(csv, catalogue, 'all', TARGET, False)
    proof = extract(primary, primary_result, graph.edges)
    verification = check_small_proof(independent, proof, incidence.origins)
    # The alternative incidence must retain every link and its exact origin.
    provenance = [[a, b, sorted(incidence.origins(a, b))] for a, b in proof['links']]
    assert all(set(map(tuple, sources)) == graph.edges[a, b] for a, b, sources in provenance)
    for link in proof['links']:
        damaged = {**proof, 'links': [item for item in proof['links'] if item != link]}
        try:
            check_small_proof(independent, damaged, incidence.origins)
        except AssertionError:
            continue
        raise AssertionError('final proof contains a removable link')
    spent = process_time() - start
    assert spent < allowance
    save(f'{name}_short', {'catalogue': name, 'proof': proof, 'provenance': provenance,
                           'replay': verification, 'cpu_seconds': spent})
    print(name, verification, spent)


if __name__ == '__main__':
    main()
