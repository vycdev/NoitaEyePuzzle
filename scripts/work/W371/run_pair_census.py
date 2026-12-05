"""Check every singleton and pair of January's forced rotational transports."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from random import Random
import resource
from time import monotonic, process_time

from run import GENERATED, RESULTS, SEED, paired_plant, rebuild_csv, stamp, write
from commute_linear import Echelon, dense_rref
from run_transport import diagonal_runs, map_decision, runs


def forced(words, rows):
    ordered = runs(words)
    assert ordered == diagonal_runs(words)
    retained = {}
    for i, (p, t, q, u, length) in enumerate(ordered, 1):
        previous = int(bool(t and u))
        pairs = tuple(dict.fromkeys(zip(rows[p][t-previous:t+length], rows[q][u-previous:u+length])))
        signs, _ = map_decision(pairs, 83)
        if signs == (True, False):
            retained[i] = pairs
    return retained


def pairs_with_equal_forms(forms):
    groups = defaultdict(list)
    for card, form in forms.items():
        groups[form].append(card)
    return sorted(pair for members in groups.values() for pair in combinations(sorted(members), 2))


def decide(selected):
    modulus = 83
    anchored = []
    explicit = []
    width = modulus + len(selected)
    for run in selected:
        start, finish = run[0]
        for left, right in run[1:]:
            row = Counter()
            row[right] += 1
            row[left] -= 1
            row[finish] -= 1
            row[start] += 1
            anchored.append({c: value for c, value in row.items() if value})
    for i, run in enumerate(selected):
        for source, target in run:
            row = [0] * width
            row[target] += 1
            row[source] -= 1
            row[modulus + i] = -1
            explicit.append(row)
    sparse = Echelon(modulus)
    for i, row in enumerate(anchored):
        sparse.insert({c: v % modulus for c, v in row.items()}, i)
    coords = range(modulus)
    forms = {card: tuple(sorted(sparse.reduce({card: 1})[0].items())) for card in coords}
    collisions = pairs_with_equal_forms(forms)
    reduced, pivots = dense_rref(explicit, width, modulus)
    free = sorted(set(range(width)) - set(pivots))
    check = {c: tuple(int(c == k) for k in free) for c in free}
    for c, row in zip(pivots, reduced):
        check[c] = tuple(-row[k] % modulus for k in free)
    assert collisions == pairs_with_equal_forms({c: check[c] for c in coords})
    assert len(pivots) == len(sparse.pivots) + len(selected)
    if not collisions:
        return {'collisions': 0, 'coordinate_rank': len(sparse.pivots)}
    a, b = collisions[0]
    zeros, terms = sparse.reduce({a: 1, b: modulus - 1})
    assert not zeros
    combination = Counter()
    for i, coefficient in terms.items():
        centered = coefficient if coefficient <= modulus // 2 else coefficient - modulus
        for label, amount in anchored[i].items():
            combination[label] += centered * amount
    assert {c: v % modulus for c, v in combination.items() if v % modulus} == {a: 1, b: modulus - 1}
    integer = {c: v for c, v in combination.items() if v} == {a: 1, b: -1}
    return {'collisions': len(collisions), 'coordinate_rank': len(sparse.pivots), 'first_pair': [a, b],
            'terms': sorted(terms.items()), 'integer_lift': integer}


def census(words, rows):
    maps = forced(words, rows)
    data = []
    for arity in (1, 2):
        for selection in combinations(maps, arity):
            result = decide([maps[i] for i in selection])
            data.append({'runs': selection, **result})
    return data


def counts(data):
    return dict(singletons=sum(len(row['runs']) == 1 for row in data),
                pairs=sum(len(row['runs']) == 2 for row in data),
                exclusions=sum(bool(row['collisions']) for row in data),
                integer_lifts=sum(row.get('integer_lift', False) for row in data))


def controls():
    words = tuple(tuple(row) for row in json.loads((GENERATED / 'incidence.json').read_text()))
    actions = tuple(dict.fromkeys(a for word in words for a in word))
    rng = Random(SEED)
    entries = []
    for _ in range(64):
        packet = paired_plant(words, actions, rng)
        if packet is None:
            continue
        pos, arb, _ = packet
        dihedral, arbitrary = counts(census(words, pos)), counts(census(words, arb))
        assert dihedral['exclusions'] == 0
        entries.append({'dihedral': dihedral, 'arbitrary': arbitrary})
        if len(entries) == 8:
            break
    assert len(entries) == 8
    return {'controls': entries}


def target():
    assert (RESULTS / 'run_pair_controls.json').exists()
    previous = ('target','target_audit','transport_target','short_transport_target')
    used = sum(json.loads((RESULTS / (name + '.json')).read_text())['cpu_seconds'] for name in previous)
    assert used < 2360
    resource.setrlimit(resource.RLIMIT_CPU, (40, 40))
    model = rebuild_csv()
    data = census(model.words, model.rows)
    total = counts(data)
    assert total['singletons'] == 10 and total['pairs'] == 45
    assert all(not row['collisions'] for row in data if len(row['runs']) == 1)
    assert any(row['runs'] == (1, 8) and row['collisions'] for row in data)
    return {'counts': total, 'entries': data}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('controls', 'target'))
    stage = parser.parse_args().stage
    now = process_time(), monotonic()
    result = controls() if stage == 'controls' else target()
    result.update(stamp(now))
    write(RESULTS / f'run_pair_{stage}.json', result)
    print(stage, {key: value for key, value in result.items() if key != 'entries'}, flush=True)


if __name__ == '__main__':
    main()
