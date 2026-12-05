"""Verify half-weight packing leaves and refine an independently replayed upper."""

import argparse
from collections import Counter
import json
import resource
from time import monotonic, process_time

from bounds_portfolio import repairs
from column_transport import Inventory, RESULTS, bitmap, bits, independent_inventory, save
from hitting_cover import ExhaustedBudget, cardinality
from mask_audit import independent_census, verify_support
from mask_search import CollisionOracle


def verify_fractional(maps, proofs, denominator):
    load = Counter()
    numerator = 0
    for row in proofs:
        weight, certificate = row['weight'], row['proof']
        assert type(weight) is int and 0 < weight <= denominator
        verify_support(maps, 83, certificate)
        numerator += weight
        for column in certificate['support']:
            load[column] += weight
    assert max(load.values(), default=0) <= denominator
    return (numerator + denominator - 1) // denominator


def augment(inv, original, deadline):
    best = [{'weight': 2, 'proof': proof} for proof in original]
    best_total = sum(p['weight'] for p in best)
    oracle = CollisionOracle(inv, deadline)
    trials = 0
    try:
        for omit, seed in enumerate(original):
            units = [proof for i, proof in enumerate(original) if i != omit]
            blocked = bitmap(c for proof in units for c in proof['support'])
            candidates = [(bitmap(seed['support']), seed), *oracle.scan(blocked)]
            for first_mask, first in candidates:
                used, saturated = first_mask, 0
                chosen = [first]
                while True:
                    chosen_masks = {bitmap(p['support']) for p in chosen}
                    options = [(s, p) for s, p in oracle.scan(blocked | saturated) if s not in chosen_masks]
                    if not options:
                        break
                    second, proof = min(options, key=lambda x: (cardinality(x[0] & used), cardinality(x[0])))
                    saturated |= used & second
                    used |= second
                    chosen.append(proof)
                total = len(units) * 2 + len(chosen)
                if total > best_total:
                    best_total = total
                    best = [{'weight': 2, 'proof': p} for p in units] + [{'weight': 1, 'proof': p} for p in chosen]
                trials += 1
    except ExhaustedBudget:
        pass
    return best, trials


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--wide', action='store_true')
    wide = parser.parse_args().wide
    resource.setrlimit(resource.RLIMIT_CPU, (14, 14))
    began, wall = process_time(), monotonic()
    _, _, maps = independent_inventory()
    inv = Inventory(maps, 83)
    if wide:
        old = json.loads((RESULTS / 'portfolio_refine.json').read_text())
        upper = bitmap(old['upper'])
        rounds = []
        while process_time() < began + 12:
            next_upper, checked = repairs(inv, [upper], began + 12, (3, 4))
            rounds.append(checked)
            if next_upper == upper:
                break
            assert cardinality(next_upper) < cardinality(upper)
            upper = next_upper
        assert not any(independent_census(maps, 83, upper)[1])
        save(RESULTS / 'portfolio_wide.json', {'upper': tuple(bits(upper)), 'restricted_trials': rounds,
             'cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall})
        print('wide upper', cardinality(upper), 'CPU seconds', process_time() - began, flush=True)
        return
    old = json.loads((RESULTS / 'bounds_portfolio.json').read_text())
    proof, trials = augment(inv, old['field_pack'], began + 6)
    lower = verify_fractional(maps, proof, 2)
    upper = bitmap(old['upper'])
    rounds = []
    while process_time() < began + 12:
        next_upper, checked = repairs(inv, [upper], began + 12)
        rounds.append(checked)
        if next_upper == upper:
            break
        assert cardinality(next_upper) < cardinality(upper)
        upper = next_upper
    assert not any(independent_census(maps, 83, upper)[1])
    save(RESULTS / 'portfolio_refine.json', {'fractional_leaf': proof, 'fractional_denominator': 2,
         'lower': lower, 'attempts': trials, 'upper': tuple(bits(upper)), 'restricted_trials': rounds,
         'cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall})
    print('fractional lower', lower, 'upper', cardinality(upper), 'CPU seconds', process_time() - began, flush=True)


if __name__ == '__main__':
    main()
