"""Fresh physical controls on the frozen catalogue incidence skeletons."""

import argparse
from collections import Counter
import json
from random import Random
from time import process_time

from run357 import CATALOGUE_CPU, RECIPES, RESULTS, eye_models, save
from commute_linear import BudgetReached
from domains import solve_domains, verify_domains
from model import Model, check_witness, physical_rows
from replay import rebuild, replay
from solve import search
from w357_controls import normalized_witness


SEED = 2026120535712


def plant(words, actions, rng):
    p = 83
    top = rng.randrange(p)
    deck = rng.sample(range(p), p)
    first = {a: (top + rng.randrange(1, p)) % p for a in actions}
    parameters = {a: (sign, (first[a] - sign * top) % p)
                  for a, sign in zip(actions, (rng.choice((-1, 1)) for _ in actions))}
    legal = {a: [(sign * x + offset) % p for x in range(p)] for a, (sign, offset) in parameters.items()}
    arbitrary = {}
    for a in actions:
        targets = rng.sample(range(p), p)
        location = targets.index(first[a])
        targets[top], targets[location] = targets[location], targets[top]
        arbitrary[a] = targets
    for a in actions:
        assert legal[a][top] == arbitrary[a][top] == first[a] != top
    positives = physical_rows(words, deck, legal, top)
    negatives = physical_rows(words, deck, arbitrary, top)
    if len(set().union(*positives)) != p or len(set().union(*negatives)) != p:
        return None
    for row in (*positives, *negatives):
        assert all(a != b for a, b in zip(row, row[1:]))
    for panel, word in enumerate(words):
        for time, glyph in enumerate(negatives[panel], 1):
            site = top
            for a in reversed(word[:time]):
                site = arbitrary[a][site]
            assert deck[site] == glyph
    witness = normalized_witness(deck, top, parameters, positives, p)
    supplied = check_witness(words, positives, p, witness, True)
    return positives, negatives, supplied


def run(catalogue):
    began = process_time()
    stages = ('', '_paths', '_short', '_sensitivity', '_integer', '_quadratic', '_cubic', '_torsion',
              '_minimum', '_domains')
    previous = sum(json.loads((RESULTS / f'{catalogue}{suffix}.json').read_text())['cpu_seconds']
                   for suffix in stages if (RESULTS / f'{catalogue}{suffix}.json').exists())
    if catalogue != 'january_50_5':
        previous += sum(json.loads((RESULTS / f'{name}.json').read_text())['cpu_seconds']
                        for name in ('intersection', 'intersection_torsion'))
    allowance = min(20, CATALOGUE_CPU - previous - 6)
    assert allowance > 4
    m, _, _, _, _ = eye_models(catalogue)
    seed = SEED + tuple(RECIPES).index(catalogue)
    rng = Random(seed)
    accepted, attempted = 0, 0
    rows, counts = [], Counter()
    for attempt in range(16):
        if process_time() > began + allowance - 5:
            break
        attempted += 1
        packet = plant(m.words, m.actions, rng)
        if packet is None:
            continue
        accepted += 1
        positives, negatives, supplied = packet
        for label, observations in (('dihedral', positives), ('arbitrary', negatives)):
            start = process_time()
            model = Model(m.words, observations, 83)
            other = rebuild(m.words, observations, 83)
            assert model.steps == other.steps and model.clauses == other.clauses
            result = search(model, False, start + 1.10)
            stage = 'sign'
            if result['status'] == 'UNKNOWN':
                result = solve_domains(model, start + 1.85)
                stage = 'domain'
                verifier = verify_domains
            else:
                def verifier(model, result, deadline):
                    return replay(model, result, False, deadline)
            try:
                check = verifier(other, result, min(start + 2.00, began + allowance - 1))
            except BudgetReached:
                result = {'status': 'UNKNOWN', 'stats': result['stats']}
                check = None
            assert not (label == 'dihedral' and result['status'] == 'UNSAT')
            counts[f'{label}_{result["status"]}'] += 1
            rows.append({'pair': accepted, 'law': label, 'screen': stage, 'status': result['status'],
                         'stats': result['stats'], 'replay': check,
                         'supplied_physical_replay': supplied if label == 'dihedral' else None})
        if accepted == 4:
            break
    spent = process_time() - began
    assert spent < allowance
    save(f'{catalogue}_sparse_controls', {'catalogue': catalogue, 'seed': seed, 'candidates': attempted,
                                          'accepted_pairs': accepted, 'counts': counts, 'entries': rows,
                                          'cpu_seconds': spent})
    print(catalogue, accepted, dict(counts), spent)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=RECIPES)
    run(parser.parse_args().stage)


if __name__ == '__main__':
    main()
